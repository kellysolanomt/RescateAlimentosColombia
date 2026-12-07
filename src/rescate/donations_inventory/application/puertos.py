"""Puertos de persistencia de DON (research R1). Todos reciben la unidad de trabajo de quien
llama y nunca leen la hora solos: `ahora` llega como parámetro (research R4)."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Protocol

from rescate.donations_inventory.domain.aviso import Aviso
from rescate.donations_inventory.domain.donacion import Donacion, SolicitudPublicacion
from rescate.donations_inventory.domain.lote import Asignacion, Lote
from rescate.shared.contratos.unidad_de_trabajo import UnidadDeTrabajo


@dataclass(frozen=True)
class FiltroCatalogo:
    """Filtros opcionales del catálogo (contracts/api.md, GET /lotes)."""

    municipio: str | None = None
    categoria: str | None = None
    disponible_minimo: Decimal | None = None  # en la unidad de cada lote (ESC-DON-46)


@dataclass(frozen=True)
class LoteEnCatalogo:
    lote: Lote
    direccion: str  # del punto de recogida de su donación


class RepositorioLotes(Protocol):
    """El agregado Lote con sus asignaciones."""

    def obtener(self, uow: UnidadDeTrabajo, lote_id: str) -> Lote | None: ...

    def obtener_para_actualizar(self, uow: UnidadDeTrabajo, lote_id: str) -> Lote | None:
        """Bloquea la fila del lote hasta el fin de la transacción (caso borde 1)."""
        ...

    def guardar(self, uow: UnidadDeTrabajo, lote: Lote) -> None: ...

    def listar_por_donante(
        self, uow: UnidadDeTrabajo, donante_id: str, desplazamiento: int, limite: int
    ) -> tuple[list[Lote], int]:
        """Todos los estados, por creación descendente; devuelve la página y el total."""
        ...

    def listar_catalogo(
        self,
        uow: UnidadDeTrabajo,
        ahora: datetime,
        filtro: FiltroCatalogo,
        desplazamiento: int,
        limite: int,
    ) -> tuple[list[LoteEnCatalogo], int]:
        """Lotes elegibles a `ahora` (Publicado y vigente por la hora, FR-005) con disponible
        > 0, ordenados por `limite_utc` y luego por id; devuelve la página y el total."""
        ...

    def bloquear_clave(self, uow: UnidadDeTrabajo, reserva_id: str, clave: str) -> None:
        """Serializa dos compromisos con la misma reserva y clave (research R2)."""
        ...

    def buscar_asignacion_por_clave(
        self, uow: UnidadDeTrabajo, reserva_id: str, clave: str
    ) -> Asignacion | None: ...

    def obtener_asignacion_para_actualizar(
        self, uow: UnidadDeTrabajo, asignacion_id: str
    ) -> Asignacion | None: ...

    def guardar_asignacion(self, uow: UnidadDeTrabajo, asignacion: Asignacion) -> None: ...


class RepositorioDonaciones(Protocol):
    def obtener(self, uow: UnidadDeTrabajo, donacion_id: str) -> Donacion | None: ...

    def guardar(self, uow: UnidadDeTrabajo, donacion: Donacion) -> None: ...


class RepositorioSolicitudes(Protocol):
    """Idempotencia de `POST /donaciones` por organización y clave."""

    def bloquear(self, uow: UnidadDeTrabajo, organizacion_id: str, clave: str) -> None: ...

    def obtener(
        self, uow: UnidadDeTrabajo, organizacion_id: str, clave: str
    ) -> SolicitudPublicacion | None: ...

    def guardar(self, uow: UnidadDeTrabajo, solicitud: SolicitudPublicacion) -> None: ...


class RepositorioAvisos(Protocol):
    """Bandeja de la plataforma (research R8)."""

    def agregar(self, uow: UnidadDeTrabajo, aviso: Aviso) -> bool:
        """Devuelve False sin guardar si el lote ya tiene un aviso de ese tipo (FR-017)."""
        ...

    def listar(
        self, uow: UnidadDeTrabajo, donante_id: str | None, desplazamiento: int, limite: int
    ) -> tuple[list[Aviso], int]:
        """Por `creado_en` descendente; `donante_id=None` lista todos (administrador)."""
        ...


@dataclass(frozen=True)
class Repositorios:
    """Los repositorios de un mismo almacenamiento (memoria o PostgreSQL)."""

    lotes: RepositorioLotes
    donaciones: RepositorioDonaciones
    solicitudes: RepositorioSolicitudes
    avisos: RepositorioAvisos
