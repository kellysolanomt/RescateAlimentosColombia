"""Publicador del outbox: entrega los eventos confirmados al bus, al menos una vez.

Si un manejador falla, el evento queda pendiente con su contador de intentos y se
reintenta en la siguiente pasada conservando su id (los consumidores deduplican).
"""

import logging
from typing import Protocol

from sqlalchemy import Engine, text

from rescate.shared.contexto import fijar_request_id, restablecer_request_id
from rescate.shared.eventos import BusEventos, EventoDominio
from rescate.shared.uow import AlmacenEnMemoria

log = logging.getLogger(__name__)


class Publicador(Protocol):
    def publicar_pendientes(self) -> int:
        """Devuelve cuántos eventos se entregaron en esta pasada."""
        ...


def _entregar(bus: BusEventos, evento: EventoDominio) -> str | None:
    # ADR-007: el consumidor trabaja con el request_id de la petición que originó el
    # evento, así sus logs se unen a ella aunque corran en el hilo del publicador.
    token = fijar_request_id(evento.request_id)
    try:
        bus.despachar(evento)
        return None
    except Exception as error:  # el outbox no debe caerse por un consumidor
        log.exception(
            "evento_no_entregado", extra={"idEvento": evento.id_evento, "tipo": evento.tipo}
        )
        return f"{type(error).__name__}: {error}"[:500]
    finally:
        restablecer_request_id(token)


class PublicadorOutboxSql:
    def __init__(self, motor: Engine, bus: BusEventos, lote: int = 100):
        self._motor, self._bus, self._lote = motor, bus, lote

    def publicar_pendientes(self) -> int:
        entregados = 0
        with self._motor.begin() as conexion:
            filas = conexion.execute(
                text(
                    """
                    SELECT id_evento, carga FROM shared.outbox
                    WHERE publicado_en IS NULL
                    ORDER BY registrado_en, id_evento
                    LIMIT :lote
                    FOR UPDATE SKIP LOCKED
                    """
                ),
                {"lote": self._lote},
            ).all()
            for id_evento, carga in filas:
                error = _entregar(self._bus, EventoDominio.desde_dict(carga))
                if error is None:
                    entregados += 1
                    conexion.execute(
                        text("UPDATE shared.outbox SET publicado_en = now() WHERE id_evento = :i"),
                        {"i": id_evento},
                    )
                else:
                    conexion.execute(
                        text(
                            "UPDATE shared.outbox SET intentos = intentos + 1, ultimo_error = :e "
                            "WHERE id_evento = :i"
                        ),
                        {"i": id_evento, "e": error},
                    )
        return entregados


class PublicadorOutboxEnMemoria:
    def __init__(self, almacen: AlmacenEnMemoria, bus: BusEventos):
        self._almacen, self._bus = almacen, bus

    def publicar_pendientes(self) -> int:
        with self._almacen.candado:
            pendientes = [e for e in self._almacen.outbox if not e.publicado]
        entregados = 0
        for entrada in pendientes:
            error = _entregar(self._bus, entrada.evento)
            if error is None:
                entrada.publicado = True
                entregados += 1
            else:
                entrada.intentos += 1
                entrada.ultimo_error = error
        return entregados
