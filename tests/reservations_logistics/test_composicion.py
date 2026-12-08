from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from rescate.main import create_app
from rescate.shared.bd import crear_motor
from rescate.shared.dependencias import construir
from rescate.shared.migraciones import aplicar


def _flujo(cfg, publicar_lote, lote_del_donante, motor=None):
    deps = construir(cfg, motor)
    eventos = []
    deps.bus.suscribir("*", eventos.append)
    app = create_app(cfg, deps)

    with TestClient(app) as cliente:
        # El lote se publica por la API de DON (inventario real; T024 de DON).
        lote_id, _ = publicar_lote(cliente, "40", donante="panaderia")

        def post(ruta, clave, cuerpo, perfil="RECEPTORA", organizacion="fundacion"):
            return cliente.post(
                ruta,
                headers={
                    "Idempotency-Key": clave,
                    "X-Actor-Usuario": "persona",
                    "X-Actor-Organizacion": organizacion,
                    "X-Actor-Perfil": perfil,
                },
                json=cuerpo,
            )

        solicitud = {"loteId": lote_id, "cantidad": "30.00000000000001"}
        creada = post("/reservas", lote_id, solicitud)
        assert creada.status_code == 201, creada.text
        reserva = creada.json()
        codigo = reserva.pop("codigo")
        assert creada.headers["Cache-Control"] == "no-store"
        saldo = Decimal("9.99999999999999")
        assert Decimal(lote_del_donante(cliente, lote_id)["disponible"]) == saldo
        repetida = post("/reservas", lote_id, solicitud)
        assert repetida.status_code == 200 and repetida.json() == reserva
        ruta = "/reservas/" + reserva["reservaId"]
        recogida = post(
            ruta + "/recogidas",
            lote_id,
            {"codigo": codigo, "cantidadEntregada": "10", "condicionesConfirmadas": True},
            perfil="DONANTE",
            organizacion="panaderia",
        )
        assert recogida.status_code == 200, recogida.text
        assert recogida.json()["cantidadFaltante"] == "20.00000000000001"
        assert "codigo" not in recogida.json()
        lote = lote_del_donante(cliente, lote_id)
        assert Decimal(lote["disponible"]) == saldo
        assert Decimal(lote["faltante"]) == Decimal("20.00000000000001")
        recibida = post(
            ruta + "/confirmaciones",
            lote_id,
            {
                "cantidadRecibida": "10",
                "costoTransporte": "0",
                "versionAvisoAceptada": "v1",
            },
        )
        assert recibida.status_code == 200, recibida.text
        assert recibida.json()["estado"] == "cerrada"

        deps.publicador.publicar_pendientes()
        propios = [e for e in eventos if e.datos.get("reservaId") == reserva["reservaId"]]
        assert {e.tipo for e in propios if e.contexto == "RES"} == {
            "ReservaCreada",
            "RecogidaRegistrada",
            "RecepcionConfirmada",
        }
        assert len([e for e in propios if e.contexto == "RES"]) == 3
        assert all(codigo not in str(e.a_dict()) for e in propios)
        confirmacion = next(e for e in propios if e.tipo == "RecepcionConfirmada")
        datos = confirmacion.a_dict()["datos"]
        assert datos["costoTransporte"] == "0"
        assert datos["avisoResponsabilidad"]["version"] == "v1"
        if motor is not None:
            with motor.connect() as conexion:
                guardada = conexion.execute(
                    text("SELECT datos FROM res.reserva WHERE id = :id"),
                    {"id": reserva["reservaId"]},
                ).scalar_one()
                assert guardada["estado"] == "cerrada"
                assert codigo not in str(guardada)


def test_flujo_con_contratos_compartidos(cfg, publicar_lote, lote_del_donante):
    """RF-RES-01/02/04/05: REST, inventario y outbox de la aplicacion."""
    _flujo(cfg, publicar_lote, lote_del_donante)


@pytest.mark.integracion
def test_flujo_con_persistencia_postgres(cfg, url_bd, publicar_lote, lote_del_donante):
    cfg.database_url = url_bd
    motor = crear_motor(cfg)
    try:
        aplicar(motor)
        _flujo(cfg, publicar_lote, lote_del_donante, motor)
    finally:
        motor.dispose()


def test_fallo_al_encolar_recogida_revierte_reserva_e_inventario(
    cfg, monkeypatch, publicar_lote, lote_del_donante
):
    """RF-RES-04: un fallo de outbox revierte la recogida en la transaccion compartida."""
    from rescate.shared.uow import UnidadDeTrabajoEnMemoria

    registrar = UnidadDeTrabajoEnMemoria.registrar_evento

    def fallar_en_recogida(uow, evento):
        if evento.tipo == "RecogidaRegistrada":
            raise RuntimeError("Fallo controlado al encolar")
        registrar(uow, evento)

    deps = construir(cfg)
    eventos = []
    deps.bus.suscribir("*", eventos.append)
    app = create_app(cfg, deps)
    titular = {
        "X-Actor-Usuario": "persona",
        "X-Actor-Organizacion": "fundacion",
        "X-Actor-Perfil": "RECEPTORA",
        "Idempotency-Key": "crear",
    }
    donante = {
        **titular,
        "X-Actor-Organizacion": "panaderia",
        "X-Actor-Perfil": "DONANTE",
        "Idempotency-Key": "recoger",
    }

    with TestClient(app) as cliente:
        # El lote se publica por la API de DON (inventario real; T024 de DON).
        lote_id, _ = publicar_lote(cliente, "40", donante="panaderia")
        creada = cliente.post(
            "/reservas", headers=titular, json={"loteId": lote_id, "cantidad": 30}
        )
        assert creada.status_code == 201, creada.text
        reserva = creada.json()
        ruta = f"/reservas/{reserva['reservaId']}/recogidas"
        entrega = {
            "codigo": reserva["codigo"],
            "cantidadEntregada": 10,
            "condicionesConfirmadas": True,
        }
        with monkeypatch.context() as cambios:
            cambios.setattr(UnidadDeTrabajoEnMemoria, "registrar_evento", fallar_en_recogida)
            fallida = cliente.post(ruta, headers=donante, json=entrega)
        assert fallida.status_code == 500
        # La recogida fallida no movió el inventario: sigue comprometido, sin faltante.
        lote = lote_del_donante(cliente, lote_id)
        assert (Decimal(lote["disponible"]), Decimal(lote["comprometida"])) == (10, 30)
        assert Decimal(lote["faltante"]) == 0
        deps.publicador.publicar_pendientes()
        # LotePublicado viene de publicar el lote por la API de DON.
        assert {evento.tipo for evento in eventos} == {
            "LotePublicado",
            "InventarioComprometido",
            "ReservaCreada",
        }

        reintento = cliente.post(ruta, headers=donante, json=entrega)
        assert reintento.status_code == 200, reintento.text
        deps.publicador.publicar_pendientes()
        assert Decimal(lote_del_donante(cliente, lote_id)["faltante"]) == 20
        assert [evento.tipo for evento in eventos].count("RecogidaRegistrada") == 1
