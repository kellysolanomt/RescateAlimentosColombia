"""Aviso de la bandeja de la plataforma (data-model.md → Aviso; research R8).

Una sola fila por aviso con el donante: el donante ve los de su organización y el
administrador todos. Como máximo uno por lote y tipo (FR-017).
"""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from rescate.donations_inventory.domain.lote import Lote

ALERTA_VENCIMIENTO = "alertaVencimiento"
RECORDATORIO_FINAL = "recordatorioFinal"  # historia 6


@dataclass(frozen=True)
class Aviso:
    id: str
    lote_id: str
    donante_id: str
    tipo: str  # igual a `tipoAlerta` de AlertaVencimientoEmitida
    fecha_limite: date
    tipo_fecha: str
    disponible: Decimal  # al momento del aviso
    creado_en: datetime

    @classmethod
    def de_lote(cls, lote: Lote, tipo: str, *, aviso_id: str, ahora: datetime) -> "Aviso":
        return cls(
            aviso_id,
            lote.id,
            lote.donante_id,
            tipo,
            lote.fecha_limite,
            lote.tipo_fecha,
            lote.disponible,
            ahora,
        )
