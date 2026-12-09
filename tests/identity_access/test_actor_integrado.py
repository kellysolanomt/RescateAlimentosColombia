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


@pytest.fixture
def integrada(cfg, publicar_lote):
    cfg.autenticacion = "iam"
    deps = construir(cfg)
    ahora = [datetime(2026, 12, 7, 16, tzinfo=UTC)]
    deps.reloj = lambda: ahora[0]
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
        # Lote publicado por la API de DON con el donante verificado (T024 de DON).
        lote_id, _ = publicar_lote(
            cliente, "40", ahora=ahora[0], cabeceras=cabeceras(token, organizaciones["DONANTE"])
        )
        yield cliente, deps, identidad, orgs, organizaciones, token, token_admin, ahora, lote_id


def cabeceras(token, org=None):
    resultado = {"Authorization": "Bearer " + token, "Idempotency-Key": str(uuid4())}
    if org:
        resultado["X-Organizacion-Id"] = org.id
    return resultado


def reservar(cliente, lote_id, headers):
    return cliente.post("/reservas", json={"loteId": lote_id, "cantidad": "2"}, headers=headers)


def test_rf_iam_02_03_no_confia_en_cabeceras_fake(integrada):
    cliente, _, _, _, orgs, _, _, _, lote_id = integrada
    respuesta = reservar(
        cliente,
        lote_id,
        {
            "X-Actor-Usuario": "falso",
            "X-Actor-Organizacion": orgs["RECEPTORA"].id,
            "X-Actor-Perfil": "ADMINISTRADOR",
        },
    )
    assert respuesta.status_code == 401


def test_rf_iam_03_reserva_con_iam_real_y_suspension(integrada, lote_del_donante):
    cliente, deps, _, _, orgs, token, _, _, lote_id = integrada
    headers = cabeceras(token, orgs["RECEPTORA"])
    creada = reservar(cliente, lote_id, headers)
    assert creada.status_code == 201
    assert creada.json()["cantidadReservada"] == "2"
    servicio = deps.extras["iam_organizaciones"]
    admin = next(
        u
        for u in deps.extras["iam_identidad"].repositorio.usuarios.values()
        if u.administrador_global
    )
    servicio.suspender(admin.id, orgs["RECEPTORA"].id, 1, "Revisión")
    negada = reservar(cliente, lote_id, cabeceras(token, orgs["RECEPTORA"]))
    assert negada.status_code == 403
    assert negada.json()["codigo"] == "organizacion_no_verificada"
    # Solo la primera reserva comprometió inventario (2 de 40).
    lote = lote_del_donante(cliente, lote_id, cabeceras=cabeceras(token, orgs["DONANTE"]))
    assert (lote["comprometida"], lote["disponible"]) == ("2", "38")


def test_rf_iam_03_seleccion_sin_membresia_y_perfil_falso(integrada):
    cliente, _, _, repo, orgs, token, _, _, lote_id = integrada
    donante = orgs["DONANTE"]
    perfil_falso = cabeceras(token, donante) | {"X-Actor-Perfil": "RECEPTORA"}
    assert reservar(cliente, lote_id, perfil_falso).status_code == 403
    receptora = orgs["RECEPTORA"]
    repo.organizaciones[receptora.id] = replace(receptora, membresias=())
    assert reservar(cliente, lote_id, cabeceras(token, receptora)).status_code == 403
    assert reservar(cliente, lote_id, cabeceras(token)).status_code == 422


@pytest.mark.parametrize("revocada", [False, True])
def test_rf_iam_02_sesion_vigente_obligatoria(integrada, revocada):
    cliente, _, identidad, _, orgs, token, _, ahora, lote_id = integrada
    if revocada:
        identidad.cerrar(token)
    else:
        ahora[0] += timedelta(minutes=30)
    assert reservar(cliente, lote_id, cabeceras(token, orgs["RECEPTORA"])).status_code == 401


def test_rf_iam_03_cum_usa_donante_y_admin_reales(integrada):
    cliente, deps, _, _, orgs, token, token_admin, _, lote_id = integrada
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
    reserva = reservar(cliente, lote_id, cabeceras(token, orgs["RECEPTORA"]))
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


@pytest.mark.parametrize("suspender_antes", [True, False])
def test_recogida_y_recepcion_con_suspension_de_receptora(
    integrada, lote_del_donante, suspender_antes
):
    cliente, _, _, _, orgs, token, token_admin, _, lote_id = integrada
    receptora = orgs["RECEPTORA"]
    donante = orgs["DONANTE"]
    creada = reservar(cliente, lote_id, cabeceras(token, receptora))
    assert creada.status_code == 201, creada.text
    reserva = creada.json()
    ruta = "/reservas/" + reserva["reservaId"]

    def suspender():
        suspendida = cliente.post(
            f"/iam/organizaciones/{receptora.id}/suspensiones",
            headers=cabeceras(token_admin),
            json={"versionEsperada": 1, "motivo": "Revision"},
        )
        assert suspendida.status_code == 201, suspendida.text

    if suspender_antes:
        suspender()
    recogida = cliente.post(
        ruta + "/recogidas",
        headers=cabeceras(token, donante),
        json={
            "codigo": reserva["codigo"],
            "cantidadEntregada": "2",
            "condicionesConfirmadas": True,
        },
    )
    if suspender_antes:
        assert recogida.status_code == 403, recogida.text
        assert recogida.json()["codigo"] == "organizacion_no_verificada"
        lote = lote_del_donante(cliente, lote_id, cabeceras=cabeceras(token, donante))
        assert (lote["disponible"], lote["comprometida"], lote["entregada"]) == ("38", "2", "0")
        return

    assert recogida.status_code == 200, recogida.text
    suspender()
    recibida = cliente.post(
        ruta + "/confirmaciones",
        headers=cabeceras(token, receptora),
        json={"cantidadRecibida": "2", "costoTransporte": "0", "versionAvisoAceptada": "v1"},
    )
    assert recibida.status_code == 200, recibida.text
    assert recibida.json()["estado"] == "cerrada"
