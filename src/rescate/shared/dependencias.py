"""Contenedor de dependencias que main.py construye y entrega a cada contexto.

Los contextos no crean sus dependencias externas: las toman de aquí. Así, cambiar un
fake por el adaptador real (Fase 2) no toca el código de los demás.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime

from sqlalchemy import Engine

from rescate.shared.config import Configuracion
from rescate.shared.contratos.autorizacion import ProveedorActor, PuertoAutorizacion
from rescate.shared.contratos.inventario import GestionInventario
from rescate.shared.eventos import BusEventos
from rescate.shared.fakes import (
    AutorizacionFake,
    InventarioFake,
    actor_desde_cabeceras,
    reloj_utc,
)
from rescate.shared.outbox import Publicador, PublicadorOutboxEnMemoria, PublicadorOutboxSql
from rescate.shared.uow import (
    AlmacenEnMemoria,
    FabricaUnidadDeTrabajo,
    UnidadDeTrabajoEnMemoria,
    UnidadDeTrabajoSql,
)


@dataclass
class Dependencias:
    configuracion: Configuracion
    unidad_de_trabajo: FabricaUnidadDeTrabajo
    publicador: Publicador
    bus: BusEventos
    autorizacion: PuertoAutorizacion
    obtener_actor: ProveedorActor
    inventario: GestionInventario
    reloj: Callable[[], datetime] = reloj_utc
    motor: Engine | None = None
    extras: dict[str, object] = field(default_factory=dict)  # puertos adicionales entre contextos


def construir(cfg: Configuracion, motor: Engine | None = None) -> Dependencias:
    bus = BusEventos()
    if motor is not None:
        fabrica: FabricaUnidadDeTrabajo = lambda: UnidadDeTrabajoSql(motor)  # noqa: E731
        publicador: Publicador = PublicadorOutboxSql(motor, bus)
    else:
        almacen = AlmacenEnMemoria()
        fabrica = lambda: UnidadDeTrabajoEnMemoria(almacen)  # noqa: E731
        publicador = PublicadorOutboxEnMemoria(almacen, bus)

    inventario = InventarioFake()
    if cfg.entorno == "local":
        inventario.agregar_lote("lote-demo-1", 40, unidad="pan")

    # Valores en modo fake; IAM y DON los reemplazan en su composicion.proveer().
    return Dependencias(
        configuracion=cfg,
        unidad_de_trabajo=fabrica,
        publicador=publicador,
        bus=bus,
        autorizacion=AutorizacionFake(),
        obtener_actor=actor_desde_cabeceras,
        inventario=inventario,
        motor=motor,
    )
