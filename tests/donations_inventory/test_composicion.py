"""Conexión de DON con la aplicación: `proveer` reemplaza el fake de inventario."""

import pytest

from rescate.donations_inventory.adapters.persistence.memoria import RepositorioLotesMemoria
from rescate.donations_inventory.adapters.persistence.sql import RepositorioLotesSql
from rescate.donations_inventory.application.inventario import ServicioInventario
from rescate.donations_inventory.composicion import repositorios
from rescate.donations_inventory.domain.lote import EstadoLote
from rescate.main import create_app
from rescate.shared.bd import crear_motor
from rescate.shared.config import Configuracion
from rescate.shared.dependencias import construir


def test_proveer_pone_el_inventario_real_en_memoria(cfg):
    deps = construir(cfg)
    create_app(cfg, deps)
    assert isinstance(deps.inventario, ServicioInventario)
    assert isinstance(repositorios(deps).lotes, RepositorioLotesMemoria)
    with deps.unidad_de_trabajo() as uow:
        assert repositorios(deps).lotes.obtener(uow, "lote-demo-1") is None


@pytest.mark.integracion
def test_proveer_usa_postgres_con_motor(cfg, url_bd):
    cfg.database_url = url_bd
    motor = crear_motor(cfg)
    try:
        deps = construir(cfg, motor)
        create_app(cfg, deps)
        assert isinstance(repositorios(deps).lotes, RepositorioLotesSql)
    finally:
        motor.dispose()


def test_en_local_sin_base_siembra_el_lote_demo():
    local = Configuracion(_env_file=None, entorno="local", database_url=None, outbox_intervalo_s=0)
    deps = construir(local)
    create_app(local, deps)
    with deps.unidad_de_trabajo() as uow:
        lote = repositorios(deps).lotes.obtener(uow, "lote-demo-1")
    assert lote is not None
    assert (lote.cantidad_total, lote.estado) == (40, EstadoLote.PUBLICADO)
    assert lote.elegible(deps.reloj())
