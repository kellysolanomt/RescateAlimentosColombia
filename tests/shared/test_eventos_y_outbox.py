from decimal import Decimal
from pathlib import Path

import pytest

from rescate.shared.contexto import (
    fijar_request_id,
    request_id_actual,
    restablecer_request_id,
)
from rescate.shared.contratos.eventos import CATALOGO, EventoFueraDeContrato, validar
from rescate.shared.eventos import TODOS, BusEventos, EventoDominio
from rescate.shared.outbox import PublicadorOutboxEnMemoria
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria

RAIZ = Path(__file__).resolve().parents[2]


def reserva_creada(**cambios) -> EventoDominio:
    datos = {
        "reservaId": "R1",
        "loteId": "L1",
        "donanteId": "D1",
        "receptoraId": "O1",
        "cantidadReservada": Decimal("7.5"),
        "unidad": "kg",
        "venceEn": "2026-12-07T18:00:00Z",
    }
    datos.update(cambios)
    return EventoDominio("ReservaCreada", "RES", "R1", datos, actor_id="U1")


def test_evento_valido_cumple_el_catalogo():
    validar(reserva_creada())


@pytest.mark.parametrize(
    ("evento", "mensaje"),
    [
        (EventoDominio("ReservaInventada", "RES", "R1", {}), "desconocido"),
        (EventoDominio("ReservaCreada", "DON", "R1", reserva_creada().datos), "lo emite RES"),
        (EventoDominio("ReservaCreada", "RES", "R1", {"reservaId": "R1"}), "obligatorios"),
        (reserva_creada(codigo="123456"), "prohibidos"),
    ],
)
def test_evento_fuera_de_contrato_se_rechaza(evento, mensaje):
    with pytest.raises(EventoFueraDeContrato, match=mensaje):
        validar(evento)


def test_serializacion_conserva_decimales_y_request_id():
    token = fijar_request_id("rid-evento")
    try:
        evento = reserva_creada()
    finally:
        restablecer_request_id(token)
    d = evento.a_dict()
    assert d["datos"]["cantidadReservada"] == "7.5"
    assert d["requestId"] == "rid-evento"
    assert EventoDominio.desde_dict(d) == EventoDominio.desde_dict(
        EventoDominio.desde_dict(d).a_dict()
    )
    assert EventoDominio.desde_dict(d).id_evento == evento.id_evento


def test_catalogo_esta_documentado():
    documento = (RAIZ / "docs/architecture/contratos-frontera.md").read_text(encoding="utf-8")
    faltan = [tipo for tipo in CATALOGO if f"`{tipo}`" not in documento]
    assert not faltan, f"Eventos del catálogo sin documentar: {faltan}"


def test_commit_deja_eventos_en_el_outbox_y_rollback_los_descarta():
    almacen = AlmacenEnMemoria()
    with UnidadDeTrabajoEnMemoria(almacen) as uow:
        uow.registrar_evento(reserva_creada())
    deshecho = []
    with pytest.raises(RuntimeError), UnidadDeTrabajoEnMemoria(almacen) as uow:
        uow.registrar_evento(reserva_creada(reservaId="R2"))
        uow.al_revertir(lambda: deshecho.append("compensado"))
        raise RuntimeError("fallo después de registrar")
    assert [e.evento.datos["reservaId"] for e in almacen.outbox] == ["R1"]
    assert deshecho == ["compensado"]


def test_publicador_entrega_una_vez_y_reintenta_con_el_mismo_id():
    almacen, bus = AlmacenEnMemoria(), BusEventos()
    with UnidadDeTrabajoEnMemoria(almacen) as uow:
        uow.registrar_evento(reserva_creada())
    recibidos, fallar = [], [True]

    def consumidor(evento: EventoDominio) -> None:
        if fallar[0]:
            fallar[0] = False
            raise RuntimeError("consumidor caído")
        recibidos.append(evento.id_evento)

    bus.suscribir("ReservaCreada", consumidor)
    publicador = PublicadorOutboxEnMemoria(almacen, bus)
    assert publicador.publicar_pendientes() == 0
    assert almacen.outbox[0].intentos == 1
    assert publicador.publicar_pendientes() == 1
    assert publicador.publicar_pendientes() == 0
    assert recibidos == [almacen.outbox[0].evento.id_evento]


def test_suscriptor_comodin_recibe_todos_los_eventos():
    bus, vistos = BusEventos(), []
    bus.suscribir(TODOS, lambda e: vistos.append(e.tipo))
    bus.despachar(reserva_creada())
    assert vistos == ["ReservaCreada"]


def test_el_consumidor_ve_el_request_id_de_la_peticion_que_origino_el_evento():
    """ADR-007: los logs del consumidor quedan unidos a la petición original."""
    almacen = AlmacenEnMemoria()
    token = fijar_request_id("req-origen")
    try:
        with UnidadDeTrabajoEnMemoria(almacen) as uow:
            uow.registrar_evento(reserva_creada())
    finally:
        restablecer_request_id(token)

    vistos = []
    bus = BusEventos()
    bus.suscribir(TODOS, lambda _evento: vistos.append(request_id_actual()))
    PublicadorOutboxEnMemoria(almacen, bus).publicar_pendientes()

    assert vistos == ["req-origen"]
    assert request_id_actual() is None  # el hilo del publicador queda limpio
