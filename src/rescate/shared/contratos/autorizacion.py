"""Contrato de autorización entre IAM y los demás contextos (contrato de frontera).

Fuente: §6 y §7 de docs/specs/identity-access/domain.md (HabilitacionDonante,
AutorizacionReserva). IAM lo implementa; DON, RES y CUM lo consumen. Mientras IAM no
se integre, `shared.fakes.AutorizacionFake` lo simula.

La autorización responde si el actor puede actuar en nombre de su organización. La
titularidad sobre un recurso (p. ej. "solo el donante titular registra la recogida") la
comprueba el contexto dueño del recurso, no IAM.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Protocol

from rescate.shared.errores import NoAutorizado, NoDisponible


class Perfil(StrEnum):
    DONANTE = "DONANTE"
    RECEPTORA = "RECEPTORA"
    ADMINISTRADOR = "ADMINISTRADOR"


class Accion(StrEnum):
    PUBLICAR = "PUBLICAR"  # DON: publicar o retirar lote propio
    RESERVAR = "RESERVAR"  # RES: crear o cancelar reserva
    REGISTRAR_RECOGIDA = "REGISTRAR_RECOGIDA"  # RES: donante titular
    CONFIRMAR_RECEPCION = "CONFIRMAR_RECEPCION"  # RES: receptora titular
    ADMINISTRAR = "ADMINISTRAR"  # IAM y CUM: verificar, suspender, auditar


class Resultado(StrEnum):
    PERMITIDO = "PERMITIDO"
    DENEGADO = "DENEGADO"
    NO_DISPONIBLE = "NO_DISPONIBLE"


class Motivo(StrEnum):
    USUARIO_INACTIVO = "USUARIO_INACTIVO"
    SIN_MEMBRESIA = "SIN_MEMBRESIA"
    PERFIL_INCOMPATIBLE = "PERFIL_INCOMPATIBLE"
    ORGANIZACION_NO_VERIFICADA = "ORGANIZACION_NO_VERIFICADA"


@dataclass(frozen=True)
class Actor:
    """Quién hace la petición. Lo construye IAM a partir de la sesión."""

    usuario_id: str
    organizacion_id: str
    perfil: Perfil


@dataclass(frozen=True)
class DecisionAutorizacion:
    resultado: Resultado
    accion: Accion
    usuario_id: str
    organizacion_id: str
    evaluado_en: datetime
    motivo: Motivo | None = None
    estado_organizacion: str | None = None
    version_autorizacion: int | None = None

    def exigir(self) -> None:
        """Lanza el error de negocio correspondiente si la decisión no es PERMITIDO.

        Estado desconocido nunca equivale a permiso (I-IAM-09).
        """
        if self.resultado is Resultado.PERMITIDO:
            return
        if self.resultado is Resultado.DENEGADO:
            motivo = self.motivo.value.lower() if self.motivo else "denegado"
            raise NoAutorizado(motivo, "El actor no está habilitado para esta operación")
        raise NoDisponible("autorizacion_no_disponible", "No fue posible evaluar la autorización")


class PuertoAutorizacion(Protocol):
    def autorizar(
        self,
        actor: Actor,
        accion: Accion,
        referencia: str | None = None,
        *,
        receptora_id: str | None = None,
    ) -> DecisionAutorizacion: ...

    # Para REGISTRAR_RECOGIDA, receptora_id procede de la reserva persistida en RES.
    # referencia conserva el ID del recurso; no sustituye la identidad de la receptora.
    # IAM deniega una receptora no verificada y no concede permiso si falta ese dato.
    # CONFIRMAR_RECEPCION admite representante activo Verificada/Suspendida; RES sigue
    # comprobando titularidad y estado Recogida. Estado/versión devueltos son del actor.


# Dependencia de FastAPI que devuelve el Actor de la petición o lanza NoAutenticado.
# IAM provee la real; en modo "fake", `shared.fakes.actor_desde_cabeceras`.
ProveedorActor = Callable[..., Actor]
