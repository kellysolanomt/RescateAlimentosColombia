from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest

from rescate.identity_access.adapters.persistence.memoria import RepositorioIdentidadMemoria
from rescate.identity_access.adapters.security.credenciales import SeguridadIdentidad
from rescate.identity_access.application.identidad import ServicioIdentidad
from rescate.shared.errores import Conflicto, NoAutenticado
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria


@pytest.fixture
def acceso():
    instante = [datetime(2026, 12, 6, 20, tzinfo=UTC)]
    almacen = AlmacenEnMemoria()
    repo = RepositorioIdentidadMemoria()
    seguridad = SeguridadIdentidad("clave-sintetica-exclusiva-de-pruebas-123456789")
    servicio = ServicioIdentidad(
        lambda: UnidadDeTrabajoEnMemoria(almacen), repo, seguridad, lambda: instante[0]
    )
    return servicio, repo, seguridad, instante


@pytest.mark.parametrize("correo", [" PERSONA@example.org ", "persona@EXAMPLE.ORG"])
def test_rf_iam_01_esc_iam_02_correo_unico(acceso, correo):
    servicio, repo, _, _ = acceso
    usuario = servicio.registrar("persona@example.org", "Persona", "contrasena-sintetica")
    with pytest.raises(Conflicto, match="correo_duplicado"):
        servicio.registrar(correo, "Otra", "otra-contrasena")
    assert repo.usuarios[usuario.id].nombre == "Persona"
    assert not usuario.administrador_global
    assert "contrasena-sintetica" not in repo.usuarios[usuario.id].hash_credencial


def test_rf_iam_01_esc_iam_02_concurrencia(acceso):
    servicio, repo, _, _ = acceso

    def registrar(_):
        try:
            servicio.registrar("unico@example.org", "Persona", "contrasena-sintetica")
            return "creada"
        except Conflicto:
            return "duplicada"

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(registrar, range(2))) == ["creada", "duplicada"]
    assert len(repo.usuarios) == 1


def test_rf_iam_02_esc_iam_05_07_limite_exacto(acceso):
    servicio, _, _, instante = acceso
    usuario = servicio.registrar("persona@example.org", "Persona", "contrasena-sintetica")
    token, sesion = servicio.iniciar("persona@example.org", "contrasena-sintetica")
    instante[0] = sesion.expira_en - timedelta(microseconds=1)
    assert servicio.autenticar(token).id == usuario.id
    instante[0] = sesion.expira_en
    with pytest.raises(NoAutenticado):
        servicio.autenticar(token)


def test_rf_iam_02_esc_iam_06_error_uniforme(acceso):
    servicio, repo, _, _ = acceso
    servicio.registrar("persona@example.org", "Persona", "contrasena-sintetica")
    mensajes = []
    for correo in ["persona@example.org", "noexiste@example.org"]:
        with pytest.raises(NoAutenticado) as error:
            servicio.iniciar(correo, "incorrecta")
        mensajes.append((error.value.codigo, error.value.mensaje))
    assert mensajes == [("credenciales_invalidas", "Credenciales inválidas")] * 2
    assert not repo.sesiones


def test_rf_iam_02_esc_iam_08_revoca_solo_sesion_actual(acceso):
    servicio, _, _, _ = acceso
    servicio.registrar("persona@example.org", "Persona", "contrasena-sintetica")
    token, _ = servicio.iniciar("persona@example.org", "contrasena-sintetica")
    otro, _ = servicio.iniciar("persona@example.org", "contrasena-sintetica")
    servicio.cerrar(token)
    with pytest.raises(NoAutenticado):
        servicio.autenticar(token)
    assert servicio.autenticar(otro).correo == "persona@example.org"


def test_rf_iam_02_esc_iam_09_usuario_deshabilitado(acceso):
    servicio, repo, _, _ = acceso
    usuario = servicio.registrar("persona@example.org", "Persona", "contrasena-sintetica")
    token, _ = servicio.iniciar("persona@example.org", "contrasena-sintetica")
    from dataclasses import replace

    repo.usuarios[usuario.id] = replace(usuario, estado="Deshabilitado")
    with pytest.raises(NoAutenticado):
        servicio.autenticar(token)
    with pytest.raises(NoAutenticado):
        servicio.iniciar("persona@example.org", "contrasena-sintetica")


def test_token_alterado_y_firma_ajena(acceso):
    servicio, _, _, _ = acceso
    usuario = servicio.registrar("persona@example.org", "Persona", "contrasena-sintetica")
    token, sesion = servicio.iniciar("persona@example.org", "contrasena-sintetica")
    ajeno = SeguridadIdentidad("otra-clave-sintetica-para-pruebas-123456789")
    for invalido in ["no-es-jwt", token + "x", ajeno.emitir(usuario.id, sesion)]:
        with pytest.raises(NoAutenticado):
            servicio.autenticar(invalido)
