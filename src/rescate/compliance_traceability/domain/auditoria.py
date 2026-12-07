"""Auditoría encadenada de CUM (RF-CUM-01, RF-CUM-02; domain.md §3.1).

Un `RegistroAuditoria` es inmutable (I-AUD-1). Su huella encadena con la del anterior:
`huella = SHA-256(huellaAnterior ‖ contenido canónico)` (I-AUD-3). La cadena es global y
su verificación detecta tanto un registro alterado como uno borrado (research R3).
"""

import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from typing import Any

from rescate.shared.eventos import EventoDominio

# Eventos que cambian una cantidad o un estado (domain.md §5.1, catálogo v1; research R2).
TIPOS_AUDITABLES = frozenset(
    {
        "OrganizacionVerificada",
        "OrganizacionSuspendida",
        "OrganizacionRechazada",
        "LotePublicado",
        "LoteRetirado",
        "LoteCerrado",
        "LoteVencido",
        "InventarioComprometido",
        "InventarioLiberado",
        "InventarioConsumido",
        "AlertaVencimientoEmitida",
        "ReservaCreada",
        "ReservaCancelada",
        "ReservaExpirada",
        "RecogidaRegistrada",
        "RecepcionConfirmada",
    }
)

# Registro propio de CUM: no viaja por el bus (contracts/eventos.md).
CONSULTA_DENEGADA = "ConsultaHistorialDenegada"

HUELLA_GENESIS = sha256(b"rescate-cum-genesis-v1").hexdigest()

_CAMPOS_REFERENCIA = ("loteId", "reservaId", "organizacionId", "asignacionId", "donacionId")
_CAMPOS_PARTICIPANTE = ("donanteId", "receptoraId", "organizacionId")


def contenido_canonico(contenido: Mapping[str, Any]) -> str:
    """JSON con claves ordenadas y sin espacios: la misma entrada da siempre el mismo texto."""
    return json.dumps(contenido, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def calcular_huella(huella_anterior: str, contenido: Mapping[str, Any]) -> str:
    return sha256((huella_anterior + contenido_canonico(contenido)).encode()).hexdigest()


def _valores(datos: Mapping[str, Any], campos: Iterable[str]) -> list[str]:
    return [str(datos[c]) for c in campos if datos.get(c) not in (None, "")]


def _sin_repetir(valores: Iterable[str]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(valores))


@dataclass(frozen=True)
class RegistroAuditoria:
    id_evento: str
    tipo: str
    contexto: str
    agregado_id: str
    actor_id: str | None
    ocurrido_en: str  # ISO 8601 UTC, tal como lo emitió el contexto
    registrado_en: str  # ISO 8601 UTC, cuando CUM lo asentó
    datos: Mapping[str, Any]
    referencias: tuple[str, ...]
    participantes: tuple[str, ...]
    huella_anterior: str
    huella: str
    secuencia: int | None = None  # la asigna el repositorio al agregarlo

    def contenido(self) -> dict[str, Any]:
        """Lo que entra en la huella: todo menos las huellas y la secuencia."""
        return {
            "idEvento": self.id_evento,
            "tipo": self.tipo,
            "contexto": self.contexto,
            "agregadoId": self.agregado_id,
            "actorId": self.actor_id,
            "ocurridoEn": self.ocurrido_en,
            "registradoEn": self.registrado_en,
            "datos": dict(self.datos),
            "referencias": list(self.referencias),
            "participantes": list(self.participantes),
        }

    @classmethod
    def desde_contenido(
        cls,
        contenido: Mapping[str, Any],
        huella_anterior: str,
        huella: str,
        secuencia: int | None = None,
    ) -> "RegistroAuditoria":
        return cls(
            id_evento=contenido["idEvento"],
            tipo=contenido["tipo"],
            contexto=contenido["contexto"],
            agregado_id=contenido["agregadoId"],
            actor_id=contenido.get("actorId"),
            ocurrido_en=contenido["ocurridoEn"],
            registrado_en=contenido["registradoEn"],
            datos=dict(contenido["datos"]),
            referencias=tuple(contenido["referencias"]),
            participantes=tuple(contenido["participantes"]),
            huella_anterior=huella_anterior,
            huella=huella,
            secuencia=secuencia,
        )

    def con_secuencia(self, secuencia: int) -> "RegistroAuditoria":
        return RegistroAuditoria.desde_contenido(
            self.contenido(), self.huella_anterior, self.huella, secuencia
        )


def _iso(momento: datetime) -> str:
    return momento.astimezone(UTC).isoformat()


def _sellar(contenido: dict[str, Any], huella_anterior: str) -> RegistroAuditoria:
    return RegistroAuditoria.desde_contenido(
        contenido, huella_anterior, calcular_huella(huella_anterior, contenido)
    )


def es_auditable(evento: EventoDominio) -> bool:
    return evento.tipo in TIPOS_AUDITABLES


def registro_de_evento(
    evento: EventoDominio, registrado_en: datetime, huella_anterior: str
) -> RegistroAuditoria:
    """Convierte un evento del catálogo en el siguiente registro de la cadena."""
    sobre = evento.a_dict()  # Decimal y fechas ya en texto: contenido estable
    datos = sobre["datos"]
    contenido = {
        "idEvento": evento.id_evento,
        "tipo": evento.tipo,
        "contexto": evento.contexto,
        "agregadoId": evento.agregado_id,
        "actorId": evento.actor_id,
        "ocurridoEn": sobre["ocurridoEnUTC"],
        "registradoEn": _iso(registrado_en),
        "datos": datos,
        "referencias": list(
            _sin_repetir([evento.agregado_id, *_valores(datos, _CAMPOS_REFERENCIA)])
        ),
        "participantes": list(_sin_repetir(_valores(datos, _CAMPOS_PARTICIPANTE))),
    }
    return _sellar(contenido, huella_anterior)


def registro_consulta_denegada(
    id_registro: str,
    identificador: str,
    usuario_id: str,
    organizacion_id: str,
    perfil: str,
    registrado_en: datetime,
    huella_anterior: str,
) -> RegistroAuditoria:
    """Una consulta de expediente negada también queda auditada (RF-CUM-02)."""
    momento = _iso(registrado_en)
    contenido = {
        "idEvento": id_registro,
        "tipo": CONSULTA_DENEGADA,
        "contexto": "CUM",
        "agregadoId": identificador,
        "actorId": usuario_id,
        "ocurridoEn": momento,
        "registradoEn": momento,
        "datos": {
            "identificador": identificador,
            "organizacionId": organizacion_id,
            "perfil": perfil,
        },
        "referencias": [identificador],
        "participantes": [],
    }
    return _sellar(contenido, huella_anterior)


@dataclass(frozen=True)
class Integridad:
    integra: bool
    primer_registro_roto: int | None
    verificados: int


def verificar_cadena(registros: Iterable[RegistroAuditoria]) -> Integridad:
    """Recorre la cadena completa en orden de secuencia (research R3).

    Falla en el primer registro cuya huella no corresponde a su contenido (alterado) o cuyo
    anterior no es la huella del registro previo (alterado o borrado en medio).
    """
    esperado = HUELLA_GENESIS
    verificados = 0
    for registro in registros:
        if registro.huella_anterior != esperado or registro.huella != calcular_huella(
            registro.huella_anterior, registro.contenido()
        ):
            return Integridad(False, registro.secuencia, verificados)
        esperado = registro.huella
        verificados += 1
    return Integridad(True, None, verificados)
