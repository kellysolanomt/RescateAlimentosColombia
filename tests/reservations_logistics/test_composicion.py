from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from rescate.main import create_app
from rescate.shared.bd import crear_motor
from rescate.shared.dependencias import construir
from rescate.shared.migraciones import aplicar


def _flujo(cfg, motor=None):
    deps = construir(cfg, motor)
    lote_id = str(uuid4())
    deps.inventario.agregar_lote(lote_id, 40, donante_id="panaderia", unidad="pan")
    eventos = []
    deps.bus.suscribir("*", eventos.append)
    app = create_app(cfg, deps)

    with TestClient(app) as cliente:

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
        if motor is not None:
            with motor.connect() as conexion:
                guardada = conexion.execute(
                    text("SELECT datos FROM res.reserva WHERE id = :id"),
                    {"id": reserva["reservaId"]},
                ).scalar_one()
                assert guardada["estado"] == "cerrada"
                assert codigo not in str(guardada)


def test_flujo_con_contratos_compartidos(cfg):
    """RF-RES-01/02/04/05: REST, inventario y outbox de la aplicacion."""
    _flujo(cfg)


@pytest.mark.integracion
def test_flujo_con_persistencia_postgres(cfg, url_bd):
    cfg.database_url = url_bd
    motor = crear_motor(cfg)
    try:
        aplicar(motor)
        _flujo(cfg, motor)
    finally:
        motor.dispose()
