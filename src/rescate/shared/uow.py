"""Unidad de trabajo: una transacción por caso de uso, con los eventos en el outbox.

Uso en un caso de uso (capa application):

    with self.unidad_de_trabajo() as uow:
        asignacion = self.inventario.comprometer(uow, lote_id, reserva.id, cantidad, clave)
        self.reservas.guardar(uow, reserva)
        uow.registrar_evento(EventoDominio("ReservaCreada", "RES", reserva.id, {...}))
    # al salir sin excepción: commit (cambios + eventos); con excepción: rollback de todo

Los adaptadores de persistencia de cada contexto usan `uow.conexion` (SQLAlchemy
Connection) para que todos escriban en la misma transacción.
"""

import json
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from types import TracebackType
from typing import Protocol, Self

from sqlalchemy import Connection, Engine, text

from rescate.shared.contratos.eventos import validar
from rescate.shared.eventos import EventoDominio


class UnidadDeTrabajo(Protocol):
    def __enter__(self) -> Self: ...
    def __exit__(
        self,
        tipo: type[BaseException] | None,
        error: BaseException | None,
        traza: TracebackType | None,
    ) -> None: ...

    @property
    def conexion(self) -> Connection:
        """Conexión transaccional; solo existe en la implementación SQL."""
        ...

    def registrar_evento(self, evento: EventoDominio) -> None: ...

    def al_revertir(self, accion: Callable[[], None]) -> None:
        """Acción que se ejecuta si la transacción se revierte. La usan los adaptadores en
        memoria (p. ej. los fakes) para deshacer su estado; lo de PostgreSQL lo deshace el
        rollback."""
        ...


FabricaUnidadDeTrabajo = Callable[[], UnidadDeTrabajo]


def _compensar(acciones: list[Callable[[], None]]) -> None:
    for accion in reversed(acciones):
        accion()


_INSERTAR_OUTBOX = text(
    """
    INSERT INTO shared.outbox
        (id_evento, tipo, contexto, version_esquema, agregado_id, ocurrido_en, request_id, carga)
    VALUES
        (:id_evento, :tipo, :contexto, :version_esquema, :agregado_id, :ocurrido_en,
         :request_id, CAST(:carga AS jsonb))
    """
)


class UnidadDeTrabajoSql:
    def __init__(self, motor: Engine):
        self._motor = motor
        self._conexion: Connection | None = None
        self._compensaciones: list[Callable[[], None]] = []

    def __enter__(self) -> Self:
        self._conexion = self._motor.connect()
        self._conexion.begin()
        self._compensaciones = []
        return self

    def __exit__(self, tipo, error, traza) -> None:
        assert self._conexion is not None
        try:
            if tipo is None:
                try:
                    self._conexion.commit()
                except Exception:
                    _compensar(self._compensaciones)
                    raise
            else:
                self._conexion.rollback()
                _compensar(self._compensaciones)
        finally:
            self._conexion.close()
            self._conexion = None
            self._compensaciones = []

    @property
    def conexion(self) -> Connection:
        if self._conexion is None:
            raise RuntimeError("La unidad de trabajo no está abierta")
        return self._conexion

    def registrar_evento(self, evento: EventoDominio) -> None:
        validar(evento)
        self.conexion.execute(
            _INSERTAR_OUTBOX,
            {
                "id_evento": evento.id_evento,
                "tipo": evento.tipo,
                "contexto": evento.contexto,
                "version_esquema": evento.version_esquema,
                "agregado_id": evento.agregado_id,
                "ocurrido_en": evento.ocurrido_en,
                "request_id": evento.request_id,
                "carga": json.dumps(evento.a_dict(), ensure_ascii=False),
            },
        )

    def al_revertir(self, accion: Callable[[], None]) -> None:
        self._compensaciones.append(accion)


@dataclass
class EntradaOutbox:
    evento: EventoDominio
    publicado: bool = False
    intentos: int = 0
    ultimo_error: str | None = None


@dataclass
class AlmacenEnMemoria:
    """Estado compartido por las unidades de trabajo en memoria de un proceso.

    El candado serializa las transacciones, como un bloqueo de fila muy grueso: sirve
    para probar concurrencia con hilos sin PostgreSQL.
    """

    outbox: list[EntradaOutbox] = field(default_factory=list)
    candado: threading.RLock = field(default_factory=threading.RLock)


class UnidadDeTrabajoEnMemoria:
    def __init__(self, almacen: AlmacenEnMemoria):
        self._almacen = almacen
        self._eventos: list[EventoDominio] = []
        self._compensaciones: list[Callable[[], None]] = []

    def __enter__(self) -> Self:
        self._almacen.candado.acquire()
        self._eventos, self._compensaciones = [], []
        return self

    def __exit__(self, tipo, error, traza) -> None:
        try:
            if tipo is None:
                self._almacen.outbox.extend(EntradaOutbox(e) for e in self._eventos)
            else:
                _compensar(self._compensaciones)
        finally:
            self._eventos, self._compensaciones = [], []
            self._almacen.candado.release()

    @property
    def conexion(self) -> Connection:
        raise RuntimeError("La unidad de trabajo en memoria no tiene conexión SQL")

    def registrar_evento(self, evento: EventoDominio) -> None:
        validar(evento)
        self._eventos.append(evento)

    def al_revertir(self, accion: Callable[[], None]) -> None:
        self._compensaciones.append(accion)
