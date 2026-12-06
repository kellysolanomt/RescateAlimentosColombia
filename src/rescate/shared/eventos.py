"""Sobre común de los eventos de dominio y bus en proceso.

Un contexto emite un evento registrándolo en su unidad de trabajo
(`uow.registrar_evento(evento)`); queda en el outbox en la misma transacción que el
cambio y el publicador lo entrega después, al menos una vez, a los suscriptores.
Los consumidores deduplican por `id_evento`.
"""

import logging
from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import uuid4

from rescate.shared.contexto import request_id_actual

log = logging.getLogger(__name__)


def _a_json(valor: Any) -> Any:
    """Decimal viaja como texto para no perder precisión; fechas en ISO 8601 UTC."""
    if isinstance(valor, Decimal):
        return str(valor)
    if isinstance(valor, datetime):
        return valor.astimezone(UTC).isoformat()
    if isinstance(valor, Enum):
        return valor.value
    if isinstance(valor, Mapping):
        return {str(k): _a_json(v) for k, v in valor.items()}
    if isinstance(valor, list | tuple):
        return [_a_json(v) for v in valor]
    return valor


@dataclass(frozen=True)
class EventoDominio:
    tipo: str
    contexto: str
    agregado_id: str
    datos: Mapping[str, Any]
    actor_id: str | None = None
    version_esquema: int = 1
    id_evento: str = field(default_factory=lambda: str(uuid4()))
    ocurrido_en: datetime = field(default_factory=lambda: datetime.now(UTC))
    request_id: str | None = field(default_factory=request_id_actual)

    def a_dict(self) -> dict[str, Any]:
        return {
            "idEvento": self.id_evento,
            "tipo": self.tipo,
            "versionEsquema": self.version_esquema,
            "contexto": self.contexto,
            "agregadoId": self.agregado_id,
            "actorId": self.actor_id,
            "ocurridoEnUTC": _a_json(self.ocurrido_en),
            "requestId": self.request_id,
            "datos": _a_json(dict(self.datos)),
        }

    @classmethod
    def desde_dict(cls, d: Mapping[str, Any]) -> "EventoDominio":
        return cls(
            tipo=d["tipo"],
            contexto=d["contexto"],
            agregado_id=d["agregadoId"],
            datos=dict(d["datos"]),
            actor_id=d.get("actorId"),
            version_esquema=int(d["versionEsquema"]),
            id_evento=str(d["idEvento"]),
            ocurrido_en=datetime.fromisoformat(d["ocurridoEnUTC"]),
            request_id=d.get("requestId"),
        )


ManejadorEvento = Callable[[EventoDominio], None]
TODOS = "*"


class BusEventos:
    """Despacho en proceso. Lo usa el publicador del outbox, no los casos de uso."""

    def __init__(self) -> None:
        self._manejadores: dict[str, list[ManejadorEvento]] = defaultdict(list)

    def suscribir(self, tipo: str, manejador: ManejadorEvento) -> None:
        self._manejadores[tipo].append(manejador)

    def despachar(self, evento: EventoDominio) -> None:
        """Lanza la primera excepción de un manejador para que el outbox reintente."""
        for manejador in [*self._manejadores.get(evento.tipo, []), *self._manejadores[TODOS]]:
            manejador(evento)
