"""Contrato GestionInventario entre DON (implementa) y RES (consume). Contrato de frontera.

Fuente: §5 de docs/specs/donations-inventory/domain.md (acordado por Kelly y Jose el
30-nov) e I-LOT-5, I-LOT-8 e I-LOT-9.

Las tres operaciones reciben la unidad de trabajo de quien llama: se ejecutan en la
MISMA transacción que la operación de RES (monolito modular, ADR-003). Si RES falla
después, todo se revierte. Mientras DON no se integre, `shared.fakes.InventarioFake`
lo simula.
"""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Protocol

from rescate.shared.contratos.unidad_de_trabajo import UnidadDeTrabajo
from rescate.shared.errores import Conflicto, NoEncontrado


@dataclass(frozen=True)
class Asignacion:
    asignacion_id: str
    lote_id: str
    reserva_id: str
    donante_id: str
    cantidad: Decimal
    unidad: str
    inicio_recogida: datetime
    fin_recogida: datetime
    plazo_aprovechamiento: datetime


@dataclass(frozen=True)
class ResultadoLiberacion:
    asignacion_id: str
    cantidad: Decimal
    volvio_al_disponible: bool  # falso si el lote ya no está vigente (T8, T12)


@dataclass(frozen=True)
class ResultadoConsumo:
    asignacion_id: str
    cantidad_entregada: Decimal
    cantidad_faltante: Decimal  # no vuelve al disponible (I-LOT-9)


class LoteNoEncontrado(NoEncontrado):
    def __init__(self, lote_id: str):
        super().__init__("lote_no_encontrado", loteId=lote_id)


class LoteNoElegible(Conflicto):
    """El lote no está Publicado o ya pasó su plazo o fecha límite."""

    def __init__(self, lote_id: str):
        super().__init__("lote_no_elegible", loteId=lote_id)


class LoteNoVigente(Conflicto):
    def __init__(self, lote_id: str):
        super().__init__("lote_no_vigente", loteId=lote_id)


class InventarioInsuficiente(Conflicto):
    """Se pide más de lo disponible; no se ajusta solo (I-LOT-5)."""

    def __init__(self, lote_id: str, disponible: Decimal):
        super().__init__("inventario_insuficiente", loteId=lote_id, disponible=str(disponible))


class AsignacionNoEncontrada(NoEncontrado):
    def __init__(self, asignacion_id: str):
        super().__init__("asignacion_no_encontrada", asignacionId=asignacion_id)


class AsignacionNoComprometida(Conflicto):
    """La asignación ya se liberó o consumió."""

    def __init__(self, asignacion_id: str):
        super().__init__("asignacion_no_comprometida", asignacionId=asignacion_id)


class GestionInventario(Protocol):
    def comprometer(
        self,
        uow: UnidadDeTrabajo,
        lote_id: str,
        reserva_id: str,
        cantidad: Decimal,
        clave_idempotencia: str,
    ) -> Asignacion:
        """Bloquea el lote, valida elegibilidad y saldo y crea la asignación.

        Repetir con la misma clave y la misma reserva devuelve la asignación original.
        """
        ...

    def liberar(self, uow: UnidadDeTrabajo, asignacion_id: str) -> ResultadoLiberacion:
        """Cancelación o expiración de la reserva (RN-04)."""
        ...

    def consumir(
        self, uow: UnidadDeTrabajo, asignacion_id: str, cantidad_entregada: Decimal
    ) -> ResultadoConsumo:
        """Recogida: cierra la asignación; el faltante no vuelve al disponible."""
        ...
