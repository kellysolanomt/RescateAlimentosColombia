"""Repositorios de DON en memoria (sin DATABASE_URL).

Guardan objetos inmutables y registran en la unidad de trabajo cómo deshacer cada cambio
(`uow.al_revertir`), como el resto de dobles en memoria. La `UnidadDeTrabajoEnMemoria`
serializa las transacciones con el candado de su almacén, así que en memoria la
concurrencia equivale al bloqueo de fila.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from rescate.donations_inventory.application.puertos import (
    FiltroCatalogo,
    LoteEnCatalogo,
    Repositorios,
)
from rescate.donations_inventory.domain.aviso import Aviso
from rescate.donations_inventory.domain.donacion import Donacion, SolicitudPublicacion
from rescate.donations_inventory.domain.lote import Asignacion, Lote
from rescate.shared.contratos.unidad_de_trabajo import UnidadDeTrabajo


def _en_catalogo(lote: Lote, ahora: datetime, filtro: FiltroCatalogo) -> bool:
    return (
        lote.elegible(ahora)
        and lote.disponible > 0
        and filtro.municipio in (None, lote.municipio)
        and filtro.categoria in (None, lote.categoria)
        and (filtro.disponible_minimo is None or lote.disponible >= filtro.disponible_minimo)
    )


def _poner(uow: UnidadDeTrabajo, registros: dict, clave: Any, valor: Any) -> None:
    anterior = registros.get(clave)

    def deshacer() -> None:
        if anterior is None:
            registros.pop(clave, None)
        else:
            registros[clave] = anterior

    registros[clave] = valor
    uow.al_revertir(deshacer)


@dataclass
class AlmacenDon:
    lotes: dict[str, Lote] = field(default_factory=dict)
    asignaciones: dict[str, Asignacion] = field(default_factory=dict)
    claves: dict[tuple[str, str], str] = field(default_factory=dict)  # (reserva, clave) -> id
    donaciones: dict[str, Donacion] = field(default_factory=dict)
    solicitudes: dict[tuple[str, str], SolicitudPublicacion] = field(default_factory=dict)
    avisos: dict[tuple[str, str], Aviso] = field(default_factory=dict)  # (lote, tipo)


class RepositorioLotesMemoria:
    def __init__(self, almacen: AlmacenDon):
        self._a = almacen

    def obtener(self, uow: UnidadDeTrabajo, lote_id: str) -> Lote | None:
        return self._a.lotes.get(lote_id)

    def obtener_para_actualizar(self, uow: UnidadDeTrabajo, lote_id: str) -> Lote | None:
        return self._a.lotes.get(lote_id)

    def guardar(self, uow: UnidadDeTrabajo, lote: Lote) -> None:
        _poner(uow, self._a.lotes, lote.id, lote)

    def listar_por_donante(
        self, uow: UnidadDeTrabajo, donante_id: str, desplazamiento: int, limite: int
    ) -> tuple[list[Lote], int]:
        propios = sorted(
            (lote for lote in self._a.lotes.values() if lote.donante_id == donante_id),
            key=lambda lote: (lote.creado_en, lote.id),
            reverse=True,
        )
        return propios[desplazamiento : desplazamiento + limite], len(propios)

    def listar_catalogo(
        self,
        uow: UnidadDeTrabajo,
        ahora: datetime,
        filtro: FiltroCatalogo,
        desplazamiento: int,
        limite: int,
    ) -> tuple[list[LoteEnCatalogo], int]:
        elegibles = sorted(
            (lote for lote in self._a.lotes.values() if _en_catalogo(lote, ahora, filtro)),
            key=lambda lote: (lote.limite_utc, lote.id),
        )
        pagina = [
            LoteEnCatalogo(lote, self._a.donaciones[lote.donacion_id].punto_recogida.direccion)
            for lote in elegibles[desplazamiento : desplazamiento + limite]
        ]
        return pagina, len(elegibles)

    def bloquear_clave(self, uow: UnidadDeTrabajo, reserva_id: str, clave: str) -> None:
        """La unidad de trabajo en memoria ya serializa las transacciones."""

    def buscar_asignacion_por_clave(
        self, uow: UnidadDeTrabajo, reserva_id: str, clave: str
    ) -> Asignacion | None:
        asignacion_id = self._a.claves.get((reserva_id, clave))
        return None if asignacion_id is None else self._a.asignaciones[asignacion_id]

    def obtener_asignacion_para_actualizar(
        self, uow: UnidadDeTrabajo, asignacion_id: str
    ) -> Asignacion | None:
        return self._a.asignaciones.get(asignacion_id)

    def guardar_asignacion(self, uow: UnidadDeTrabajo, asignacion: Asignacion) -> None:
        _poner(uow, self._a.asignaciones, asignacion.id, asignacion)
        _poner(
            uow,
            self._a.claves,
            (asignacion.reserva_id, asignacion.clave_idempotencia),
            asignacion.id,
        )


class RepositorioDonacionesMemoria:
    def __init__(self, almacen: AlmacenDon):
        self._a = almacen

    def obtener(self, uow: UnidadDeTrabajo, donacion_id: str) -> Donacion | None:
        return self._a.donaciones.get(donacion_id)

    def guardar(self, uow: UnidadDeTrabajo, donacion: Donacion) -> None:
        _poner(uow, self._a.donaciones, donacion.id, donacion)


class RepositorioSolicitudesMemoria:
    def __init__(self, almacen: AlmacenDon):
        self._a = almacen

    def bloquear(self, uow: UnidadDeTrabajo, organizacion_id: str, clave: str) -> None:
        """La unidad de trabajo en memoria ya serializa las transacciones."""

    def obtener(
        self, uow: UnidadDeTrabajo, organizacion_id: str, clave: str
    ) -> SolicitudPublicacion | None:
        return self._a.solicitudes.get((organizacion_id, clave))

    def guardar(self, uow: UnidadDeTrabajo, solicitud: SolicitudPublicacion) -> None:
        _poner(uow, self._a.solicitudes, (solicitud.organizacion_id, solicitud.clave), solicitud)


class RepositorioAvisosMemoria:
    def __init__(self, almacen: AlmacenDon):
        self._a = almacen

    def agregar(self, uow: UnidadDeTrabajo, aviso: Aviso) -> bool:
        if (aviso.lote_id, aviso.tipo) in self._a.avisos:
            return False
        _poner(uow, self._a.avisos, (aviso.lote_id, aviso.tipo), aviso)
        return True

    def listar(
        self, uow: UnidadDeTrabajo, donante_id: str | None, desplazamiento: int, limite: int
    ) -> tuple[list[Aviso], int]:
        visibles = sorted(
            (a for a in self._a.avisos.values() if donante_id in (None, a.donante_id)),
            key=lambda aviso: (aviso.creado_en, aviso.id),
            reverse=True,
        )
        return visibles[desplazamiento : desplazamiento + limite], len(visibles)


def repositorios_en_memoria(almacen: AlmacenDon | None = None) -> Repositorios:
    if almacen is None:
        almacen = AlmacenDon()
    return Repositorios(
        RepositorioLotesMemoria(almacen),
        RepositorioDonacionesMemoria(almacen),
        RepositorioSolicitudesMemoria(almacen),
        RepositorioAvisosMemoria(almacen),
    )
