"""Inicialización administrativa local; nunca parte del autorregistro HTTP."""

from collections.abc import Callable
from datetime import datetime
from typing import Protocol

from rescate.identity_access.domain.identidad import normalizar_correo
from rescate.shared.contratos.unidad_de_trabajo import FabricaUnidadDeTrabajo, UnidadDeTrabajo


class PuertoInicializacion(Protocol):
    def inicializar(self, uow: UnidadDeTrabajo, correo: str, instante: datetime) -> str: ...


class ServicioInicializacion:
    def __init__(
        self,
        fabrica: FabricaUnidadDeTrabajo,
        repositorio: PuertoInicializacion,
        reloj: Callable[[], datetime],
    ):
        self.fabrica, self.repositorio, self.reloj = fabrica, repositorio, reloj

    def inicializar(self, correo: str) -> str:
        correo = normalizar_correo(correo)
        with self.fabrica() as uow:
            usuario_id = self.repositorio.inicializar(uow, correo, self.reloj())
        return usuario_id
