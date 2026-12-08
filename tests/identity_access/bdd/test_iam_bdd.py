import os
from dataclasses import replace
from datetime import UTC, date, datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pytest_bdd import given, parsers, scenario, then, when

from rescate.identity_access.application.autorizacion import ServicioAutorizacion
from rescate.identity_access.domain.organizaciones import (
    Criterio,
    DatosOrganizacion,
    Evidencia,
    Membresia,
    Organizacion,
    PerfilOrganizacion,
)
from rescate.main import create_app
from rescate.shared.contratos.autorizacion import Accion, Actor, Motivo, Perfil, Resultado
from rescate.shared.dependencias import construir
from rescate.shared.errores import DatosInvalidos
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria

FEATURE = os.environ.get("IAM_BDD_FEATURE", "../../../docs/specs/identity-access/scenarios.feature")


@scenario(FEATURE, "Solicitar organización sin aprobarla")
def test_esc_iam_01():
    pass


@scenario(FEATURE, "Rechazar sesión en el límite de expiración")
def test_esc_iam_07():
    pass


@scenario(FEATURE, "Habilitar publicación de donante verificado")
def test_esc_iam_11():
    pass


@scenario(FEATURE, "Impedir aprobación sin logística certificada")
def test_esc_iam_17():
    pass


@scenario(FEATURE, "Denegar publicación tras suspensión confirmada")
def test_esc_iam_29():
    pass


@pytest.fixture
def mundo(cfg, publicar_lote, lote_del_donante):
    ahora = [datetime(2026, 11, 30, 15, tzinfo=UTC)]
    deps = construir(cfg)
    deps.reloj = lambda: ahora[0]
    almacen = AlmacenEnMemoria()
    deps.unidad_de_trabajo = lambda: UnidadDeTrabajoEnMemoria(almacen)
    with TestClient(create_app(cfg, deps)) as cliente:
        # Lote publicado por la API de DON (inventario real; T024 de DON).
        lote_id, _ = publicar_lote(cliente, "40", ahora=ahora[0])
        inventario_anterior = lote_del_donante(cliente, lote_id)
        identidad = deps.extras["iam_identidad"]
        organizaciones = deps.extras["iam_organizaciones"]
        usuario = identidad.registrar("usuario@example.test", "U-01", "sintetica")
        admin = identidad.registrar("admin@example.test", "A-01", "sintetica")
        identidad.repositorio.usuarios[admin.id] = replace(admin, administrador_global=True)
        token, sesion = identidad.iniciar(usuario.correo, "sintetica")
        yield dict(
            almacen=almacen,
            leer_lote=lambda: lote_del_donante(cliente, lote_id),
            inventario_anterior=inventario_anterior,
            ahora=ahora,
            cliente=cliente,
            identidad=identidad,
            servicio=organizaciones,
            repo=organizaciones.repositorio,
            usuario=usuario,
            admin=admin,
            token=token,
            sesion=sesion,
            autorizacion=ServicioAutorizacion(
                deps.unidad_de_trabajo,
                identidad.repositorio,
                organizaciones.repositorio,
                deps.reloj,
            ),
        )


def org_sintetica(mundo, perfil, estado, miembro=True):
    org = Organizacion(
        str(uuid4()),
        "Organización sintética",
        perfil,
        estado,
        membresias=(Membresia(mundo["usuario"].id, perfil.value, True),) if miembro else (),
        datos=DatosOrganizacion("SINTETICA", str(uuid4()), "Funza", "Contacto"),
    )
    mundo["repo"].organizaciones[org.id] = org
    mundo["org"] = org
    return org


@given('el usuario activo "U-01" autenticado y la identificación sintética "ORG-001" no registrada')
def usuario_autenticado(mundo):
    assert mundo["identidad"].autenticar(mundo["token"]).id == mundo["usuario"].id
    assert not mundo["repo"].organizaciones


@when(
    'solicita la organización "Panadería Funza" con perfil "Donante", '
    'municipio "Funza" y contacto "contacto@example.test"'
)
def solicitar(mundo):
    mundo["org"] = mundo["servicio"].solicitar(
        mundo["usuario"].id,
        "Panadería Funza",
        PerfilOrganizacion.DONANTE,
        DatosOrganizacion("SINTETICA", "ORG-001", "Funza", "contacto@example.test"),
    )


@then('se crea una organización "Pendiente"')
def pendiente(mundo):
    assert mundo["repo"].organizaciones[mundo["org"].id].estado == "Pendiente"


@then('no se concede habilitación para publicar ni rol "Administrador"')
def sin_privilegios(mundo):
    assert not mundo["identidad"].repositorio.usuarios[mundo["usuario"].id].administrador_global
    assert not mundo["org"].membresias
    assert (
        mundo["autorizacion"]
        .autorizar(Actor(mundo["usuario"].id, mundo["org"].id, Perfil.DONANTE), Accion.PUBLICAR)
        .resultado
        is Resultado.DENEGADO
    )


@given(parsers.parse('una sesión que expira a las "{instante}"'))
def sesion_limite(mundo, instante):
    assert mundo["sesion"].expira_en == datetime.fromisoformat(instante)


@when('se solicita una operación protegida a las "2026-11-30T15:30:00Z"')
def usar_sesion_expirada(mundo):
    mundo["ahora"][0] = datetime(2026, 11, 30, 15, 30, tzinfo=UTC)
    mundo["respuesta"] = mundo["cliente"].delete(
        "/iam/sesiones/actual", headers={"Authorization": "Bearer " + mundo["token"]}
    )


@then("se responde 401 sin ejecutar la operación")
def expiracion_http(mundo):
    assert mundo["respuesta"].status_code == 401
    assert mundo["identidad"].repositorio.sesiones[mundo["sesion"].id].revocada_en is None


@given('el usuario activo "U-01" con membresía Donante activa en "O-01"')
def miembro_donante(mundo):
    org_sintetica(mundo, PerfilOrganizacion.DONANTE, "Verificada")


@given('"O-01" está "Verificada" con perfil "Donante"')
def estado_donante(mundo):
    assert mundo["org"].estado == "Verificada"
    assert mundo["org"].perfil is PerfilOrganizacion.DONANTE


@when('DON consulta la habilitación "PUBLICAR" para "U-01" y "O-01"')
@when('DON solicita una nueva habilitación "PUBLICAR"')
def publicar(mundo):
    mundo["decision"] = mundo["autorizacion"].autorizar(
        Actor(mundo["usuario"].id, mundo["org"].id, Perfil.DONANTE), Accion.PUBLICAR
    )


@then('IAM devuelve "PERMITIDO" para esa organización y acción')
def permitido(mundo):
    decision = mundo["decision"]
    assert decision.resultado is Resultado.PERMITIDO
    assert decision.organizacion_id == mundo["org"].id and decision.accion is Accion.PUBLICAR


@then("IAM no modifica ningún lote")
def sin_inventario(mundo):
    # Mismo lote, contadores y estado que antes de autorizar; sin nada comprometido.
    lote = mundo["leer_lote"]()
    assert lote == mundo["inventario_anterior"]
    assert lote["comprometida"] == "0"
    assert mundo["repo"].organizaciones[mundo["org"].id] == mundo["org"]
    assert not mundo["repo"].movimientos and not mundo["repo"].decisiones


@given(
    '"O-02" Receptora Pendiente con ESAL y objeto social revisados '
    "pero sin evidencia de logística certificada"
)
def sin_logistica(mundo):
    org = org_sintetica(mundo, PerfilOrganizacion.RECEPTORA, "Pendiente", miembro=False)
    for criterio in (Criterio.ESAL, Criterio.OBJETO_SOCIAL):
        org = mundo["servicio"].agregar_evidencia(
            mundo["admin"].id,
            org.id,
            org.version,
            Evidencia(
                str(uuid4()),
                criterio,
                "sintetica",
                "sintetico",
                "Emisor sintético",
                date(2026, 11, 29),
                "Aceptada",
            ),
        )
    mundo["org"] = org


@when('un administrador intenta aprobar "O-02"')
def aprobar_incompleto(mundo):
    with pytest.raises(DatosInvalidos) as error:
        org = mundo["org"]
        mundo["servicio"].decidir(
            mundo["admin"].id,
            org.id,
            org.version,
            True,
            "Revisión sintética",
            tuple(e.id for e in org.evidencias),
        )
    mundo["error"] = error.value


@then('se informa "EVIDENCIA_INCOMPLETA"')
def evidencia_incompleta(mundo):
    assert mundo["error"].codigo == "evidencia_incompleta"


@then('"O-02" permanece "Pendiente" sin evento "OrganizacionVerificada"')
def sin_aprobar(mundo):
    assert mundo["repo"].organizaciones[mundo["org"].id] == mundo["org"]
    assert not mundo["repo"].decisiones
    # Solo eventos de IAM: el lote de DON que prepara el mundo deja su LotePublicado.
    assert not [e for e in mundo["almacen"].outbox if e.evento.contexto == "IAM"]


@given('"O-01" Donante cuya suspensión ya fue confirmada')
def suspender(mundo):
    org = org_sintetica(mundo, PerfilOrganizacion.DONANTE, "Verificada")
    mundo["org"], _ = mundo["servicio"].suspender(
        mundo["admin"].id, org.id, org.version, "Revisión requerida"
    )


@given('"U-01" conserva una sesión y membresía Donante activas')
def sesion_previa(mundo):
    assert mundo["identidad"].autenticar(mundo["token"]).id == mundo["usuario"].id
    assert mundo["org"].membresias[0].activa


@then('IAM devuelve "DENEGADO" con motivo "ORGANIZACION_NO_VERIFICADA"')
def denegado(mundo):
    assert mundo["decision"].resultado is Resultado.DENEGADO
    assert mundo["decision"].motivo is Motivo.ORGANIZACION_NO_VERIFICADA
