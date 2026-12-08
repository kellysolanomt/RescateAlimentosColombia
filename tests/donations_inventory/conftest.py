"""Apoyo de las pruebas de DON: hora controlada, almacén en memoria y siembra de lotes."""

from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from rescate.donations_inventory.adapters.persistence.memoria import repositorios_en_memoria
from rescate.donations_inventory.application.inventario import ServicioInventario
from rescate.donations_inventory.application.puertos import Repositorios
from rescate.donations_inventory.domain.donacion import Donacion, PuntoRecogida
from rescate.donations_inventory.domain.lote import (
    DatosLote,
    EstadoLote,
    Lote,
    VentanaRecogida,
    crear_lote,
)
from rescate.donations_inventory.domain.tiempo import COLOMBIA
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria

# Antecedentes de scenarios.feature: "2026-12-01 10:00" en Colombia.
AHORA = datetime(2026, 12, 1, 10, tzinfo=COLOMBIA)


def hora(texto: str) -> datetime:
    return datetime.fromisoformat(texto).replace(tzinfo=COLOMBIA)


@dataclass
class Reloj:
    ahora: datetime = AHORA

    def __call__(self) -> datetime:
        return self.ahora

    def avanzar(self, **delta) -> None:
        self.ahora += timedelta(**delta)


def datos_lote(**cambios) -> DatosLote:
    base = DatosLote(
        alimento="pan tajado",
        categoria="CAT-01",
        cantidad=Decimal(40),
        unidad="unidad",
        peso_unitario_kg=Decimal("0.5"),
        fecha_limite=date(2026, 12, 10),
        tipo_fecha="duracionMinima",
        plazo_aprovechamiento=hora("2026-12-08 18:00"),
        ventana=VentanaRecogida(hora("2026-12-08 08:00"), hora("2026-12-08 18:00")),
        conservacion="lugar fresco y seco",
        declaracion_aptitud=True,
    )
    return replace(base, **cambios)


def sembrar(
    repos: Repositorios,
    uow,
    *,
    donante_id: str = "org-espiga",
    municipio: str = "Funza",
    ahora: datetime = AHORA,
    lote_id: str | None = None,
    **cambios,
) -> Lote:
    """Guarda una donación de un lote (publicado si los datos son válidos)."""
    sufijo = uuid4().hex[:10]  # únicos también en PostgreSQL, que conserva los datos
    lote_id = lote_id or f"L-{sufijo}"
    donacion_id = f"D-{sufijo}"
    lote = crear_lote(
        datos_lote(**cambios),
        lote_id=lote_id,
        donacion_id=donacion_id,
        donante_id=donante_id,
        municipio=municipio,
        ahora=ahora,
        declarante="usuario-" + donante_id,
    )
    with uow() as u:
        repos.donaciones.guardar(
            u,
            Donacion(
                donacion_id,
                donante_id,
                PuntoRecogida("Cra 10 # 5-20", municipio),
                (lote_id,),
                ahora,
                ahora if lote.estado is EstadoLote.PUBLICADO else None,
            ),
        )
        repos.lotes.guardar(u, lote)
    return lote


@dataclass
class EntornoMemoria:
    almacen: AlmacenEnMemoria = field(default_factory=AlmacenEnMemoria)
    repos: Repositorios = field(default_factory=repositorios_en_memoria)
    reloj: Reloj = field(default_factory=Reloj)

    def uow(self) -> UnidadDeTrabajoEnMemoria:
        return UnidadDeTrabajoEnMemoria(self.almacen)

    @property
    def inventario(self) -> ServicioInventario:
        return ServicioInventario(self.repos.lotes, self.reloj)

    def sembrar(self, **cambios) -> Lote:
        return sembrar(self.repos, self.uow, **cambios)

    def lote(self, lote_id: str) -> Lote:
        with self.uow() as u:
            return self.repos.lotes.obtener(u, lote_id)

    def eventos(self, tipo: str | None = None) -> list:
        return [
            entrada.evento
            for entrada in self.almacen.outbox
            if tipo is None or entrada.evento.tipo == tipo
        ]


@pytest.fixture
def mem() -> EntornoMemoria:
    return EntornoMemoria()
