from dataclasses import replace
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from rescate.identity_access.domain.organizaciones import (
    DatosOrganizacion,
    Membresia,
    Organizacion,
    PerfilOrganizacion,
)
from rescate.main import create_app
from rescate.shared.dependencias import construir
from rescate.shared.fakes import InventarioFake


@pytest.fixture
def integrada(cfg):
    cfg.autenticacion = "iam"
    deps = construir(cfg)
    ahora = [datetime(2026, 12, 7, 16, tzinfo=UTC)]
    deps.reloj = lambda: ahora[0]
    deps.inventario = InventarioFake(deps.reloj)
    with TestClient(create_app(cfg, deps)) as cliente:
        identidad = deps.extras["iam_identidad"]
        orgs = deps.extras["iam_organizaciones"].repositorio
        usuario = identidad.registrar("representante@example.org", "Representante", "sintetica")
        admin = identidad.registrar("admin@example.org", "Admin", "sintetica")
        identidad.repositorio.usuarios[admin.id] = replace(admin, administrador_global=True)
        organizaciones = {}
        for perfil in PerfilOrganizacion:
            org = Organizacion(
                str(uuid4()),
                "Organización sintética",
                perfil,
                "Verificada",
                membresias=(Membresia(usuario.id, perfil.value, True),),
                datos=DatosOrganizacion("SINTETICA", str(uuid4()), "Funza", "Contacto"),
            )
            orgs.organizaciones[org.id] = org
            organizaciones[perfil.value] = org
        token, _ = identidad.iniciar(usuario.correo, "sintetica")
        token_admin, _ = identidad.iniciar(admin.correo, "sintetica")
        # Inventario fake explícito: la implementación DON no está integrada aún.
        deps.inventario.agregar_lote(
            "lote-iam", 40, unidad="pan", donante_id=organizaciones["DONANTE"].id
        )
        yield cliente, deps, identidad, orgs, organizaciones, token, token_admin, ahora


def cabeceras(token, org=None):
    resultado = {"Authorization": "Bearer " + token, "Idempotency-Key": str(uuid4())}
    if org:
        resultado["X-Organizacion-Id"] = org.id
    return resultado


def reservar(cliente, headers):
    return cliente.post("/reservas", json={"loteId": "lote-iam", "cantidad": "2"}, headers=headers)


def test_rf_iam_02_03_no_confia_en_cabeceras_fake(integrada):
    cliente, _, _, _, orgs, _, _, _ = integrada
    respuesta = reservar(
        cliente,
        {
            "X-Actor-Usuario": "falso",
            "X-Actor-Organizacion": orgs["RECEPTORA"].id,
            "X-Actor-Perfil": "ADMINISTRADOR",
        },
    )
    assert respuesta.status_code == 401


def test_rf_iam_03_reserva_con_iam_real_y_suspension(integrada):
    cliente, deps, _, _, orgs, token, _, _ = integrada
    headers = cabeceras(token, orgs["RECEPTORA"])
    creada = reservar(cliente, headers)
    assert creada.status_code == 201
    assert creada.json()["cantidadReservada"] == "2"
    servicio = deps.extras["iam_organizaciones"]
    admin = next(
        u
        for u in deps.extras["iam_identidad"].repositorio.usuarios.values()
        if u.administrador_global
    )
    servicio.suspender(admin.id, orgs["RECEPTORA"].id, 1, "Revisión")
    negada = reservar(cliente, cabeceras(token, orgs["RECEPTORA"]))
    assert negada.status_code == 403
    assert negada.json()["codigo"] == "organizacion_no_verificada"
    assert len(deps.inventario.asignaciones) == 1


def test_rf_iam_03_seleccion_sin_membresia_y_perfil_falso(integrada):
    cliente, _, _, repo, orgs, token, _, _ = integrada
    donante = orgs["DONANTE"]
    perfil_falso = cabeceras(token, donante) | {"X-Actor-Perfil": "RECEPTORA"}
    assert reservar(cliente, perfil_falso).status_code == 403
    receptora = orgs["RECEPTORA"]
    repo.organizaciones[receptora.id] = replace(receptora, membresias=())
    assert reservar(cliente, cabeceras(token, receptora)).status_code == 403
    assert reservar(cliente, cabeceras(token)).status_code == 422


@pytest.mark.parametrize("revocada", [False, True])
def test_rf_iam_02_sesion_vigente_obligatoria(integrada, revocada):
    cliente, _, identidad, _, orgs, token, _, ahora = integrada
    if revocada:
        identidad.cerrar(token)
    else:
        ahora[0] += timedelta(minutes=30)
    assert reservar(cliente, cabeceras(token, orgs["RECEPTORA"])).status_code == 401


def test_rf_iam_03_cum_usa_donante_y_admin_reales(integrada):
    cliente, deps, _, _, orgs, token, token_admin, _ = integrada
    respuesta = cliente.post(
        "/prevalidaciones",
        headers=cabeceras(token, orgs["DONANTE"]),
        json={
            "categoria": "CAT-01",
            "descripcion": "Pan sintético",
            "cantidad": "2",
            "unidad": "pan",
            "fechaLimite": "2026-12-10",
            "tipoFecha": "estimada",
            "conservacion": "Lugar seco",
        },
    )
    assert respuesta.status_code == 201
    reserva = reservar(cliente, cabeceras(token, orgs["RECEPTORA"]))
    assert reserva.status_code == 201
    deps.publicador.publicar_pendientes()
    # El catálogo de auditoría incluye ReservaCreada, no el resultado consultivo de prevalidación.
    id = reserva.json()["reservaId"]
    expediente = cliente.get("/auditoria/expedientes/" + id, headers=cabeceras(token_admin))
    assert expediente.status_code == 200
    assert expediente.json()["registros"]
    assert cliente.get("/auditoria/expedientes/" + id, headers=cabeceras(token)).status_code == 422


def test_produccion_rechaza_autenticacion_fake(cfg):
    cfg.entorno = "produccion"
    cfg.autenticacion = "fake"
    with pytest.raises(ValueError, match="AUTENTICACION=iam"):
        create_app(cfg, construir(cfg))
