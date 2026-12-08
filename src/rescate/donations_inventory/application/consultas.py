"""Consultas de solo lectura de DON: «mis lotes» (RF-DON-10, FR-019), el catálogo
(RF-DON-05, FR-004, FR-005) y la bandeja de avisos (RF-DON-06, FR-015)."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from rescate.donations_inventory.application.puertos import (
    FiltroCatalogo,
    LoteEnCatalogo,
    RepositorioAvisos,
    RepositorioLotes,
)
from rescate.donations_inventory.domain.aviso import Aviso
from rescate.donations_inventory.domain.lote import Lote
from rescate.shared.contratos.autorizacion import Accion, Actor, Perfil, PuertoAutorizacion
from rescate.shared.contratos.unidad_de_trabajo import FabricaUnidadDeTrabajo
from rescate.shared.errores import NoAutorizado


@dataclass(frozen=True)
class PaginaLotes:
    lotes: tuple[Lote, ...]
    total: int
    ahora: datetime  # para calcular `vigente` con la misma hora de la consulta


class ServicioLotesDonante:
    def __init__(
        self,
        unidad_de_trabajo: FabricaUnidadDeTrabajo,
        lotes: RepositorioLotes,
        reloj: Callable[[], datetime],
    ):
        self._uow = unidad_de_trabajo
        self._lotes = lotes
        self._reloj = reloj

    def listar(self, actor: Actor, pagina: int, tamano: int) -> PaginaLotes:
        """Todos los estados, solo de la organización del actor (I-DON-2)."""
        if actor.perfil is not Perfil.DONANTE:
            raise NoAutorizado("perfil_incompatible", "Solo un donante consulta sus lotes")
        with self._uow() as uow:
            lotes, total = self._lotes.listar_por_donante(
                uow, actor.organizacion_id, (pagina - 1) * tamano, tamano
            )
        return PaginaLotes(tuple(lotes), total, self._reloj())


@dataclass(frozen=True)
class PaginaCatalogo:
    lotes: tuple[LoteEnCatalogo, ...]
    total: int


class ServicioCatalogo:
    """Cualquier actor autenticado lo consulta; no pasa por `autorizar` (research R3)."""

    def __init__(
        self,
        unidad_de_trabajo: FabricaUnidadDeTrabajo,
        lotes: RepositorioLotes,
        reloj: Callable[[], datetime],
    ):
        self._uow = unidad_de_trabajo
        self._lotes = lotes
        self._reloj = reloj

    def consultar(self, filtro: FiltroCatalogo, pagina: int, tamano: int) -> PaginaCatalogo:
        """Elegibles por la hora, no por el estado guardado (ESC-DON-50)."""
        with self._uow() as uow:
            lotes, total = self._lotes.listar_catalogo(
                uow, self._reloj(), filtro, (pagina - 1) * tamano, tamano
            )
        return PaginaCatalogo(tuple(lotes), total)


@dataclass(frozen=True)
class PaginaAvisos:
    avisos: tuple[Aviso, ...]
    total: int


class ServicioAvisos:
    """Bandeja de avisos (RF-DON-06, FR-015): el donante ve los de su organización y el
    administrador, con `ADMINISTRAR` permitido por IAM, todos."""

    def __init__(
        self,
        unidad_de_trabajo: FabricaUnidadDeTrabajo,
        autorizacion: PuertoAutorizacion,
        avisos: RepositorioAvisos,
    ):
        self._uow = unidad_de_trabajo
        self._autorizacion = autorizacion
        self._avisos = avisos

    def listar(self, actor: Actor, pagina: int, tamano: int) -> PaginaAvisos:
        if actor.perfil is Perfil.DONANTE:
            donante: str | None = actor.organizacion_id
        elif actor.perfil is Perfil.ADMINISTRADOR:
            self._autorizacion.autorizar(actor, Accion.ADMINISTRAR).exigir()
            donante = None
        else:
            raise NoAutorizado("perfil_incompatible", "Solo un donante o un administrador")
        with self._uow() as uow:
            avisos, total = self._avisos.listar(uow, donante, (pagina - 1) * tamano, tamano)
        return PaginaAvisos(tuple(avisos), total)
