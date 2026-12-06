from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum


class EstadoReserva(StrEnum):
    ACTIVA = "activa"
    CANCELADA = "cancelada"
    EXPIRADA = "expirada"
    RECOGIDA = "recogida"
    CERRADA = "cerrada"


@dataclass(frozen=True)
class Asignacion:
    id: str
    donante: str
    unidad: str
    inicio: datetime
    fin: datetime
    aprovechamiento: datetime


@dataclass(frozen=True)
class Reserva:
    id: str
    lote: str
    receptora: str
    asignacion: Asignacion
    cantidad: Decimal
    vence: datetime
    codigo_hash: str | None
    estado: EstadoReserva = EstadoReserva.ACTIVA
    entregada: Decimal | None = None
    recibida: Decimal | None = None
