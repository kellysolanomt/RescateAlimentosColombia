"""Contra PostgreSQL real. Se omiten si no hay DATABASE_URL (ver README)."""

from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import text

from rescate.shared.bd import bd_disponible, crear_motor
from rescate.shared.config import Configuracion
from rescate.shared.eventos import BusEventos, EventoDominio
from rescate.shared.migraciones import aplicar
from rescate.shared.outbox import PublicadorOutboxSql
from rescate.shared.uow import UnidadDeTrabajoSql

pytestmark = pytest.mark.integracion


@pytest.fixture
def motor(url_bd):
    motor = crear_motor(Configuracion(_env_file=None, database_url=url_bd))
    aplicar(motor)
    with motor.begin() as c:
        c.execute(text("DELETE FROM shared.outbox"))
    yield motor
    motor.dispose()


def evento(reserva_id: str) -> EventoDominio:
    return EventoDominio(
        "ReservaCancelada",
        "RES",
        reserva_id,
        {
            "reservaId": reserva_id,
            "loteId": "L1",
            "donanteId": "D1",
            "receptoraId": "O1",
            "cantidadReservada": Decimal("3"),
            "unidad": "kg",
        },
    )


def pendientes(motor) -> int:
    with motor.connect() as c:
        return c.execute(
            text("SELECT count(*) FROM shared.outbox WHERE publicado_en IS NULL")
        ).scalar_one()


def test_migraciones_son_idempotentes(motor):
    assert aplicar(motor) == []
    assert bd_disponible(motor)


def test_outbox_se_confirma_o_revierte_con_la_transaccion(motor):
    with UnidadDeTrabajoSql(motor) as uow:
        uow.registrar_evento(evento("R1"))
    compensado = []
    with pytest.raises(RuntimeError), UnidadDeTrabajoSql(motor) as uow:
        uow.registrar_evento(evento("R2"))
        uow.al_revertir(lambda: compensado.append(True))
        raise RuntimeError("fallo antes del commit")
    assert pendientes(motor) == 1
    assert compensado == [True]


def test_publicador_sql_entrega_y_reintenta_conservando_el_id(motor):
    with UnidadDeTrabajoSql(motor) as uow:
        uow.registrar_evento(evento(str(uuid4())))
    bus, recibidos, fallar = BusEventos(), [], [True]

    def consumidor(e: EventoDominio) -> None:
        if fallar[0]:
            fallar[0] = False
            raise RuntimeError("caído")
        recibidos.append(e)

    bus.suscribir("ReservaCancelada", consumidor)
    publicador = PublicadorOutboxSql(motor, bus)
    assert publicador.publicar_pendientes() == 0
    assert publicador.publicar_pendientes() == 1
    assert pendientes(motor) == 0
    assert recibidos[0].datos["cantidadReservada"] == "3"
