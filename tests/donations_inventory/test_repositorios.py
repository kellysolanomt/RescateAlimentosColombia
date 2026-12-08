"""Repositorios en memoria de DON: ida y vuelta y reversión con la unidad de trabajo."""

from datetime import date, datetime
from decimal import Decimal

import pytest

from rescate.donations_inventory.adapters.persistence.memoria import repositorios_en_memoria
from rescate.donations_inventory.domain.donacion import (
    Donacion,
    PuntoRecogida,
    SolicitudPublicacion,
)
from rescate.donations_inventory.domain.lote import (
    Asignacion,
    DatosLote,
    VentanaRecogida,
    crear_lote,
)
from rescate.donations_inventory.domain.tiempo import COLOMBIA
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria

AHORA = datetime(2026, 12, 1, 10, tzinfo=COLOMBIA)


def _lote(lote_id: str, donante: str = "org-espiga", creado: datetime = AHORA):
    datos = DatosLote(
        "arroz",
        "CAT-02",
        Decimal(40),
        "kg",
        Decimal(1),
        date(2026, 12, 20),
        "duracionMinima",
        datetime(2026, 12, 10, 18, tzinfo=COLOMBIA),
        VentanaRecogida(
            datetime(2026, 12, 10, 8, tzinfo=COLOMBIA), datetime(2026, 12, 10, 18, tzinfo=COLOMBIA)
        ),
        "seco",
        True,
    )
    return crear_lote(
        datos,
        lote_id=lote_id,
        donacion_id="D-01",
        donante_id=donante,
        municipio="Funza",
        ahora=creado,
        declarante="u",
    )


@pytest.fixture
def entorno():
    almacen = AlmacenEnMemoria()
    return repositorios_en_memoria(), lambda: UnidadDeTrabajoEnMemoria(almacen)


def test_ida_y_vuelta_de_donacion_lote_asignacion_y_solicitud(entorno):
    repos, uow = entorno
    donacion = Donacion("D-01", "org-espiga", PuntoRecogida("Cra 1", "Funza"), ("L-01",), AHORA)
    lote = _lote("L-01")
    asignacion = Asignacion.nueva("A-1", "L-01", "R-01", "k-01", Decimal(30), AHORA)
    solicitud = SolicitudPublicacion("org-espiga", "pub-1", "huella", "D-01", AHORA)
    with uow() as u:
        repos.donaciones.guardar(u, donacion)
        repos.lotes.guardar(u, lote)
        repos.lotes.guardar_asignacion(u, asignacion)
        repos.solicitudes.guardar(u, solicitud)
    with uow() as u:
        assert repos.donaciones.obtener(u, "D-01") == donacion
        assert repos.lotes.obtener(u, "L-01") == lote
        assert repos.lotes.obtener_para_actualizar(u, "L-01") == lote
        assert repos.lotes.buscar_asignacion_por_clave(u, "R-01", "k-01") == asignacion
        assert repos.lotes.buscar_asignacion_por_clave(u, "R-02", "k-01") is None
        assert repos.lotes.obtener_asignacion_para_actualizar(u, "A-1") == asignacion
        assert repos.solicitudes.obtener(u, "org-espiga", "pub-1") == solicitud
        assert repos.solicitudes.obtener(u, "otra-org", "pub-1") is None
        assert repos.lotes.obtener(u, "no-existe") is None


def test_listar_por_donante_pagina_y_ordena_por_creacion_descendente(entorno):
    repos, uow = entorno
    with uow() as u:
        repos.lotes.guardar(u, _lote("L-01"))
        repos.lotes.guardar(u, _lote("L-02", creado=AHORA.replace(hour=11)))
        repos.lotes.guardar(u, _lote("L-03", donante="otra-org"))
    with uow() as u:
        lotes, total = repos.lotes.listar_por_donante(u, "org-espiga", 0, 1)
        assert total == 2 and [lote.id for lote in lotes] == ["L-02"]
        lotes, _ = repos.lotes.listar_por_donante(u, "org-espiga", 1, 1)
        assert [lote.id for lote in lotes] == ["L-01"]


def test_la_reversion_deshace_los_cambios_en_memoria(entorno):
    repos, uow = entorno
    lote = _lote("L-01")
    with uow() as u:
        repos.lotes.guardar(u, lote)
    with pytest.raises(RuntimeError), uow() as u:
        repos.lotes.guardar(u, lote.comprometer(Decimal(30)))
        repos.lotes.guardar_asignacion(
            u, Asignacion.nueva("A-1", "L-01", "R-01", "k", Decimal(30), AHORA)
        )
        repos.donaciones.guardar(
            u, Donacion("D-09", "org", PuntoRecogida("Cra 1", "Funza"), ("L-01",), AHORA)
        )
        raise RuntimeError("falla de quien llama")
    with uow() as u:
        assert repos.lotes.obtener(u, "L-01").disponible == 40
        assert repos.lotes.obtener_asignacion_para_actualizar(u, "A-1") is None
        assert repos.lotes.buscar_asignacion_por_clave(u, "R-01", "k") is None
        assert repos.donaciones.obtener(u, "D-09") is None
