from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rescate.identity_access.adapters.persistence.memoria import RepositorioIdentidadMemoria
from rescate.identity_access.adapters.persistence.organizaciones_memoria import (
    RepositorioOrganizacionesMemoria,
)
from rescate.identity_access.application.autorizacion import ServicioAutorizacion
from rescate.identity_access.domain.identidad import Usuario
from rescate.identity_access.domain.organizaciones import (
    Membresia,
    Organizacion,
    PerfilOrganizacion,
)
from rescate.shared.contratos.autorizacion import Accion, Actor, Motivo, Perfil, Resultado
from rescate.shared.errores import NoAutorizado, NoDisponible
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria


@pytest.fixture
def permisos():
    almacen = AlmacenEnMemoria()
    usuarios = RepositorioIdentidadMemoria()
    usuarios.usuarios["persona"] = Usuario("persona", "p@example.org", "Persona", "hash")
    usuarios.usuarios["admin"] = Usuario(
        "admin", "a@example.org", "Admin", "hash", administrador_global=True
    )
    orgs = RepositorioOrganizacionesMemoria()
    for perfil in PerfilOrganizacion:
        orgs.organizaciones[perfil.value] = Organizacion(
            perfil.value,
            "Organización sintética",
            perfil,
            "Verificada",
            4,
            membresias=(Membresia("persona", perfil.value, True),),
        )
    instante = datetime(2026, 12, 7, 12, tzinfo=UTC)
    servicio = ServicioAutorizacion(
        lambda: UnidadDeTrabajoEnMemoria(almacen), usuarios, orgs, lambda: instante
    )
    return servicio, usuarios, orgs, almacen, instante


@pytest.mark.parametrize(
    ("perfil", "accion"), [(Perfil.DONANTE, Accion.PUBLICAR), (Perfil.RECEPTORA, Accion.RESERVAR)]
)
def test_rf_iam_03_esc_iam_11_13_permite_sin_mutar(permisos, perfil, accion):
    servicio, _, orgs, almacen, instante = permisos
    org = orgs.organizaciones[perfil]
    decision = servicio.autorizar(Actor("persona", perfil.value, perfil), accion, "recurso-ajeno")
    decision.exigir()
    assert decision.resultado is Resultado.PERMITIDO
    assert decision.evaluado_en == instante
    assert decision.version_autorizacion == 4
    assert decision.estado_organizacion == "Verificada"
    assert orgs.organizaciones[perfil] == org and not almacen.outbox


@pytest.mark.parametrize("estado", ["Pendiente", "Rechazada", "Suspendida"])
def test_rf_iam_03_05_esc_iam_12_20_29_estado_vigente(permisos, estado):
    servicio, _, orgs, _, _ = permisos
    actor = Actor("persona", "DONANTE", Perfil.DONANTE)
    assert servicio.autorizar(actor, Accion.PUBLICAR).resultado is Resultado.PERMITIDO
    orgs.organizaciones["DONANTE"] = replace(
        orgs.organizaciones["DONANTE"], estado=estado, version=5
    )
    decision = servicio.autorizar(actor, Accion.PUBLICAR)
    assert decision.motivo is Motivo.ORGANIZACION_NO_VERIFICADA
    assert decision.version_autorizacion == 5
    with pytest.raises(NoAutorizado):
        decision.exigir()


@pytest.mark.parametrize("membresias", [(), (Membresia("ajeno", "DONANTE", True),)])
def test_rf_iam_03_esc_iam_10_14_sin_membresia_propia(permisos, membresias):
    servicio, _, orgs, _, _ = permisos
    orgs.organizaciones["DONANTE"] = replace(orgs.organizaciones["DONANTE"], membresias=membresias)
    decision = servicio.autorizar(Actor("persona", "DONANTE", Perfil.DONANTE), Accion.PUBLICAR)
    assert decision.resultado is Resultado.DENEGADO
    assert decision.motivo is Motivo.SIN_MEMBRESIA


def test_rf_iam_03_esc_iam_14_baja_membresia_no_usa_cache(permisos):
    servicio, _, orgs, _, _ = permisos
    actor = Actor("persona", "DONANTE", Perfil.DONANTE)
    assert servicio.autorizar(actor, Accion.PUBLICAR).resultado is Resultado.PERMITIDO
    orgs.organizaciones["DONANTE"] = replace(
        orgs.organizaciones["DONANTE"], membresias=(Membresia("persona", "DONANTE", False),)
    )
    assert servicio.autorizar(actor, Accion.PUBLICAR).motivo is Motivo.SIN_MEMBRESIA


@pytest.mark.parametrize(
    ("organizacion", "perfil", "accion"),
    [
        ("DONANTE", Perfil.RECEPTORA, Accion.PUBLICAR),
        ("RECEPTORA", Perfil.DONANTE, Accion.PUBLICAR),
        ("DONANTE", Perfil.DONANTE, Accion.RESERVAR),
    ],
)
def test_rf_iam_03_esc_iam_15_no_confia_en_perfil_actor(permisos, organizacion, perfil, accion):
    servicio, _, _, _, _ = permisos
    assert servicio.autorizar(Actor("persona", organizacion, perfil), accion).motivo is (
        Motivo.PERFIL_INCOMPATIBLE
    )


def test_rf_iam_03_esc_iam_15_rol_membresia_incompatible(permisos):
    servicio, _, orgs, _, _ = permisos
    orgs.organizaciones["DONANTE"] = replace(
        orgs.organizaciones["DONANTE"], membresias=(Membresia("persona", "RECEPTORA", True),)
    )
    assert servicio.autorizar(
        Actor("persona", "DONANTE", Perfil.DONANTE), Accion.PUBLICAR
    ).motivo is (Motivo.PERFIL_INCOMPATIBLE)


def test_rf_iam_03_administrador_global_actual_sin_membresia(permisos):
    servicio, usuarios, _, _, _ = permisos
    actor = Actor("admin", "", Perfil.ADMINISTRADOR)
    assert servicio.autorizar(actor, Accion.ADMINISTRAR).resultado is Resultado.PERMITIDO
    usuarios.usuarios["admin"] = replace(usuarios.usuarios["admin"], administrador_global=False)
    assert servicio.autorizar(actor, Accion.ADMINISTRAR).resultado is Resultado.DENEGADO
    assert (
        servicio.autorizar(Actor("persona", "", Perfil.ADMINISTRADOR), Accion.ADMINISTRAR).resultado
        is Resultado.DENEGADO
    )


@pytest.mark.parametrize("ausente", [False, True])
def test_rf_iam_02_03_usuario_actual_inactivo_o_ausente(permisos, ausente):
    servicio, usuarios, _, _, _ = permisos
    if ausente:
        usuarios.usuarios.pop("persona")
    else:
        usuarios.usuarios["persona"] = replace(usuarios.usuarios["persona"], estado="Inactivo")
    assert servicio.autorizar(
        Actor("persona", "DONANTE", Perfil.DONANTE), Accion.PUBLICAR
    ).motivo is (Motivo.USUARIO_INACTIVO)


def test_rf_iam_03_organizacion_inexistente_no_concede(permisos):
    servicio, _, _, _, _ = permisos
    assert servicio.autorizar(
        Actor("persona", "ajena", Perfil.DONANTE), Accion.PUBLICAR
    ).motivo is (Motivo.SIN_MEMBRESIA)


def test_rf_iam_05_esc_iam_21_persistencia_no_disponible(permisos, monkeypatch):
    servicio, _, orgs, _, _ = permisos

    def fallar(*_):
        raise NoDisponible("persistencia_no_disponible")

    monkeypatch.setattr(orgs, "obtener", fallar)
    decision = servicio.autorizar(Actor("persona", "DONANTE", Perfil.DONANTE), Accion.PUBLICAR)
    assert decision.resultado is Resultado.NO_DISPONIBLE
    assert decision.motivo is None and decision.version_autorizacion is None
    with pytest.raises(NoDisponible):
        decision.exigir()


@pytest.mark.parametrize("accion", [Accion.REGISTRAR_RECOGIDA])
def test_operaciones_existentes_pendientes_no_heredan_reglas_fake(permisos, accion):
    servicio, _, _, _, _ = permisos
    decision = servicio.autorizar(Actor("persona", "DONANTE", Perfil.DONANTE), accion)
    assert decision.resultado is Resultado.NO_DISPONIBLE


@pytest.mark.parametrize("estado", ["Verificada", "Suspendida"])
def test_recepcion_representante_activo_puede_cerrar_aun_suspendida(permisos, estado):
    servicio, _, orgs, _, _ = permisos
    orgs.organizaciones["RECEPTORA"] = replace(orgs.organizaciones["RECEPTORA"], estado=estado)
    decision = servicio.autorizar(
        Actor("persona", "RECEPTORA", Perfil.RECEPTORA),
        Accion.CONFIRMAR_RECEPCION,
        "reserva-existente",
    )
    assert decision.resultado is Resultado.PERMITIDO
    assert servicio.autorizar(
        Actor("persona", "RECEPTORA", Perfil.RECEPTORA), Accion.RESERVAR
    ).resultado is (Resultado.PERMITIDO if estado == "Verificada" else Resultado.DENEGADO)


@pytest.mark.parametrize("estado", ["Pendiente", "Rechazada"])
def test_recepcion_no_habilita_otros_estados(permisos, estado):
    servicio, _, orgs, _, _ = permisos
    orgs.organizaciones["RECEPTORA"] = replace(orgs.organizaciones["RECEPTORA"], estado=estado)
    assert (
        servicio.autorizar(
            Actor("persona", "RECEPTORA", Perfil.RECEPTORA), Accion.CONFIRMAR_RECEPCION
        ).resultado
        is Resultado.DENEGADO
    )


@pytest.mark.parametrize("estado", ["Verificada", "Suspendida", "Pendiente", "Rechazada"])
def test_recogida_evalua_receptora_de_reserva(permisos, estado):
    servicio, _, orgs, _, _ = permisos
    orgs.organizaciones["RECEPTORA"] = replace(orgs.organizaciones["RECEPTORA"], estado=estado)
    decision = servicio.autorizar(
        Actor("persona", "DONANTE", Perfil.DONANTE),
        Accion.REGISTRAR_RECOGIDA,
        "reserva-existente",
        receptora_id="RECEPTORA",
    )
    assert decision.resultado is (
        Resultado.PERMITIDO if estado == "Verificada" else Resultado.DENEGADO
    )


def test_recogida_id_no_reemplaza_titularidad_ni_membresia(permisos):
    servicio, _, orgs, _, _ = permisos
    orgs.organizaciones["DONANTE"] = replace(orgs.organizaciones["DONANTE"], membresias=())
    decision = servicio.autorizar(
        Actor("persona", "DONANTE", Perfil.DONANTE),
        Accion.REGISTRAR_RECOGIDA,
        "reserva-existente",
        receptora_id="RECEPTORA",
    )
    assert decision.motivo is Motivo.SIN_MEMBRESIA


def test_recepcion_suspendida_sin_membresia_activa_denegada(permisos):
    servicio, _, orgs, _, _ = permisos
    orgs.organizaciones["RECEPTORA"] = replace(
        orgs.organizaciones["RECEPTORA"],
        estado="Suspendida",
        membresias=(Membresia("persona", "RECEPTORA", False),),
    )
    assert (
        servicio.autorizar(
            Actor("persona", "RECEPTORA", Perfil.RECEPTORA), Accion.CONFIRMAR_RECEPCION
        ).motivo
        is Motivo.SIN_MEMBRESIA
    )
