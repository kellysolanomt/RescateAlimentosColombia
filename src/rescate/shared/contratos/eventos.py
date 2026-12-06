"""Catálogo de eventos de dominio, versión 1 (contrato de frontera).

Fuente: §4 de docs/specs/donations-inventory/domain.md, §2 de reservations-logistics,
§7 de identity-access y §5 de compliance-traceability. Lo documenta
docs/architecture/contratos-frontera.md. Cambiar un evento (nombre o campo obligatorio)
se hace por PR a `shared/` revisado por el dueño emisor y por CUM.

`campos` son los obligatorios dentro de `datos`; se permiten campos adicionales.
"""

from dataclasses import dataclass

from rescate.shared.eventos import EventoDominio


@dataclass(frozen=True)
class DefinicionEvento:
    contexto: str
    campos: frozenset[str]
    version: int = 1


def _def(contexto: str, *campos: str) -> DefinicionEvento:
    return DefinicionEvento(contexto, frozenset(campos))


_ORGANIZACION = (
    "organizacionId",
    "perfil",
    "estadoAnterior",
    "estadoNuevo",
    "versionOrganizacion",
    "decisionId",
    "motivo",
)
_LOTE = ("loteId", "donanteId", "estadoNuevo")
_RESERVA = ("reservaId", "loteId", "donanteId", "receptoraId", "cantidadReservada", "unidad")

CATALOGO: dict[str, DefinicionEvento] = {
    # IAM
    "OrganizacionVerificada": _def("IAM", *_ORGANIZACION),
    "OrganizacionSuspendida": _def("IAM", *_ORGANIZACION),
    "OrganizacionRechazada": _def("IAM", *_ORGANIZACION),
    # DON
    "LotePublicado": _def(
        "DON",
        "loteId",
        "donacionId",
        "donanteId",
        "categoria",
        "unidad",
        "cantidad",
        "plazoAprovechamiento",
        "fechaLimite",
    ),
    "LoteRetirado": _def("DON", *_LOTE),
    "LoteCerrado": _def("DON", *_LOTE),
    "LoteVencido": _def("DON", *_LOTE),
    "InventarioComprometido": _def(
        "DON",
        "loteId",
        "asignacionId",
        "reservaId",
        "cantidad",
        "unidad",
        "disponibleRestante",
    ),
    "InventarioLiberado": _def(
        "DON",
        "loteId",
        "asignacionId",
        "reservaId",
        "cantidad",
        "unidad",
        "volvioAlDisponible",
    ),
    "InventarioConsumido": _def(
        "DON",
        "loteId",
        "asignacionId",
        "reservaId",
        "cantidadEntregada",
        "cantidadFaltante",
        "unidad",
    ),
    "AlertaVencimientoEmitida": _def("DON", "loteId", "donanteId", "tipoAlerta"),
    # RES
    "ReservaCreada": _def("RES", *_RESERVA, "venceEn"),
    "ReservaCancelada": _def("RES", *_RESERVA),
    "ReservaExpirada": _def("RES", *_RESERVA),
    "RecogidaRegistrada": _def("RES", *_RESERVA, "cantidadEntregada", "cantidadFaltante"),
    "RecepcionConfirmada": _def(
        "RES",
        *_RESERVA,
        "cantidadEntregada",
        "cantidadRecibida",
        "costoTransporte",
        "avisoResponsabilidad",
        "novedades",
    ),
    # CUM
    "SoporteDonacionEmitido": _def("CUM", "soporteId", "reservaId", "consecutivo"),
    "PrevalidacionCompletada": _def("CUM", "prevalidacionId", "loteId", "resultado", "modo"),
    "PrevalidacionDegradada": _def("CUM", "prevalidacionId", "loteId", "resultado", "modo"),
}

# Nunca viajan en un evento (RN de seguridad: códigos de recogida, credenciales).
CAMPOS_PROHIBIDOS = frozenset({"codigo", "codigoRecogida", "contrasena", "password", "token"})


class EventoFueraDeContrato(ValueError):
    """Error de programación: el evento no cumple el catálogo. No se traduce a HTTP."""


def validar(evento: EventoDominio) -> None:
    definicion = CATALOGO.get(evento.tipo)
    if definicion is None:
        raise EventoFueraDeContrato(f"Evento desconocido: {evento.tipo}")
    if evento.contexto != definicion.contexto:
        raise EventoFueraDeContrato(
            f"{evento.tipo} lo emite {definicion.contexto}, no {evento.contexto}"
        )
    if evento.version_esquema != definicion.version:
        raise EventoFueraDeContrato(
            f"{evento.tipo} está en la versión {definicion.version}, no {evento.version_esquema}"
        )
    faltantes = definicion.campos - set(evento.datos)
    if faltantes:
        raise EventoFueraDeContrato(f"{evento.tipo} sin campos obligatorios: {sorted(faltantes)}")
    prohibidos = CAMPOS_PROHIBIDOS & set(evento.datos)
    if prohibidos:
        raise EventoFueraDeContrato(f"{evento.tipo} con campos prohibidos: {sorted(prohibidos)}")
