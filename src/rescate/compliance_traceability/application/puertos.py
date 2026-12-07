"""Puertos de salida de CUM. Sin frameworks (ADR-001): los implementan los adaptadores."""

from typing import Protocol

from rescate.compliance_traceability.domain.auditoria import RegistroAuditoria
from rescate.compliance_traceability.domain.prevalidacion import DatosExtraidos, Prevalidacion
from rescate.shared.contratos.unidad_de_trabajo import UnidadDeTrabajo


class RepositorioAuditoria(Protocol):
    def bloquear_cadena(self, uow: UnidadDeTrabajo) -> None:
        """Serializa el asiento hasta el fin de la transacción (research R3)."""
        ...

    def existe(self, uow: UnidadDeTrabajo, id_evento: str) -> bool: ...
    def ultima_huella(self, uow: UnidadDeTrabajo) -> str | None: ...
    def agregar(self, uow: UnidadDeTrabajo, registro: RegistroAuditoria) -> RegistroAuditoria:
        """Agrega al final de la cadena y devuelve el registro con su secuencia."""
        ...

    def buscar_por_referencia(
        self, uow: UnidadDeTrabajo, identificador: str
    ) -> list[RegistroAuditoria]:
        """Registros con el identificador en sus referencias, en orden de secuencia."""
        ...

    def todos_en_orden(self, uow: UnidadDeTrabajo) -> list[RegistroAuditoria]: ...


class RepositorioPrevalidaciones(Protocol):
    def guardar(self, uow: UnidadDeTrabajo, prevalidacion: Prevalidacion) -> None: ...
    def obtener(self, uow: UnidadDeTrabajo, prevalidacion_id: str) -> Prevalidacion | None: ...


# --- Extractor de etiquetas (IA) y sus fallas tipadas (research R7) -----------------------


class FallaIA(Exception):
    """Base: la IA no dio un resultado utilizable. El caso de uso responde con reglas."""


class IATiempoAgotado(FallaIA):
    """Superó el tiempo límite, o el cortocircuito está abierto."""


class IAErrorProveedor(FallaIA):
    """El proveedor respondió con error o no se pudo conectar."""


class IASalidaInvalida(FallaIA):
    """La respuesta no cumple el esquema esperado."""


class IADeshabilitada(FallaIA):
    """No hay clave configurada o la IA está apagada por configuración."""


class ExtractorEtiquetas(Protocol):
    modelo: str
    version_prompt: str

    def extraer(self, imagen: bytes, mime: str) -> DatosExtraidos:
        """Lee producto, fecha límite y tipo de fecha. Lanza una subclase de `FallaIA`."""
        ...
