"""DON contra PostgreSQL real: esquema `don`, restricciones e inventario con bloqueo de fila.

Requieren DATABASE_URL (fixture `url_bd`); sin ella se omiten.
"""

from datetime import date, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from rescate.donations_inventory.adapters.persistence.sql import repositorios_sql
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
from rescate.shared.bd import crear_motor
from rescate.shared.migraciones import aplicar
from rescate.shared.uow import UnidadDeTrabajoSql

pytestmark = pytest.mark.integracion

D = Decimal
AHORA = datetime(2026, 12, 1, 10, tzinfo=COLOMBIA)


@pytest.fixture
def motor(cfg, url_bd):
    cfg.database_url = url_bd
    motor = crear_motor(cfg)
    aplicar(motor)
    yield motor
    motor.dispose()


def _id(prefijo: str) -> str:
    return f"{prefijo}-{uuid4().hex[:12]}"


def sembrar_lote(motor, cantidad=None, **cambios):
    """Guarda una donación con un lote publicado y devuelve el lote."""
    cantidad = D(40) if cantidad is None else cantidad
    repos = repositorios_sql()
    donacion_id, lote_id = _id("D"), _id("L")
    datos = DatosLote(
        "pan",
        "CAT-01",
        cantidad,
        "unidad",
        D("0.5"),
        cambios.pop("fecha_limite", date(2026, 12, 20)),
        "duracionMinima",
        datetime(2026, 12, 10, 18, tzinfo=COLOMBIA),
        VentanaRecogida(
            datetime(2026, 12, 10, 8, tzinfo=COLOMBIA), datetime(2026, 12, 10, 18, tzinfo=COLOMBIA)
        ),
        "seco",
        True,
    )
    lote = crear_lote(
        datos,
        lote_id=lote_id,
        donacion_id=donacion_id,
        donante_id=cambios.pop("donante_id", "org-espiga"),
        municipio="Funza",
        ahora=AHORA,
        declarante="u",
    )
    with UnidadDeTrabajoSql(motor) as uow:
        repos.donaciones.guardar(
            uow,
            Donacion(
                donacion_id, lote.donante_id, PuntoRecogida("Cra 1", "Funza"), (lote_id,), AHORA
            ),
        )
        repos.lotes.guardar(uow, lote)
    return lote


# --- Base (T005) ------------------------------------------------------------------------


def test_la_migracion_crea_el_esquema_don(motor):
    with motor.connect() as conexion:
        tablas = set(
            conexion.execute(
                text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'don'")
            ).scalars()
        )
    assert {"donacion", "lote", "asignacion", "aviso", "solicitud_publicacion"} <= tablas


def test_check_de_i_lot_5_impide_disponible_negativo(motor):
    lote = sembrar_lote(motor)
    with (
        pytest.raises(IntegrityError, match="lote_disponible_no_negativo"),
        motor.begin() as conexion,
    ):
        conexion.execute(
            text("UPDATE don.lote SET comprometida = cantidad_total + 1 WHERE id = :id"),
            {"id": lote.id},
        )


def test_unique_por_reserva_y_clave(motor):
    lote = sembrar_lote(motor)
    repos = repositorios_sql()
    reserva = _id("R")
    with UnidadDeTrabajoSql(motor) as uow:
        repos.lotes.guardar_asignacion(
            uow, Asignacion.nueva(_id("A"), lote.id, reserva, "k-01", D(1), AHORA)
        )
        # la misma clave con otra reserva es otra asignación (ESC-DON-54)
        repos.lotes.guardar_asignacion(
            uow, Asignacion.nueva(_id("A"), lote.id, _id("R"), "k-01", D(1), AHORA)
        )
    with (
        pytest.raises(IntegrityError, match="asignacion_clave_por_reserva"),
        UnidadDeTrabajoSql(motor) as uow,
    ):
        repos.lotes.guardar_asignacion(
            uow, Asignacion.nueva(_id("A"), lote.id, reserva, "k-01", D(1), AHORA)
        )


def test_check_de_municipio(motor):
    with pytest.raises(IntegrityError, match="donacion_municipio_check"), motor.begin() as conexion:
        conexion.execute(
            text(
                "INSERT INTO don.donacion (id, donante_id, direccion, municipio, lotes, creada_en) "
                "VALUES (:id, 'org', 'Calle 1', 'Bogotá', ARRAY['L-1'], now())"
            ),
            {"id": _id("D")},
        )


def test_ida_y_vuelta_de_los_repositorios_sql(motor):
    repos = repositorios_sql()
    lote = sembrar_lote(motor, cantidad=D("40.5"))
    asignacion = Asignacion.nueva(_id("A"), lote.id, _id("R"), "k-01", D("30.25"), AHORA)
    org, clave = _id("org"), "pub-1"
    with UnidadDeTrabajoSql(motor) as uow:
        repos.lotes.guardar(uow, lote.comprometer(D("30.25")))
        repos.lotes.guardar_asignacion(uow, asignacion)
        repos.solicitudes.guardar(
            uow, SolicitudPublicacion(org, clave, "huella", lote.donacion_id, AHORA)
        )
    with UnidadDeTrabajoSql(motor) as uow:
        leido = repos.lotes.obtener_para_actualizar(uow, lote.id)
        assert leido == lote.comprometer(D("30.25"))
        assert leido.disponible == D("10.25")
        assert repos.lotes.buscar_asignacion_por_clave(uow, asignacion.reserva_id, "k-01") == (
            asignacion
        )
        assert repos.lotes.obtener_asignacion_para_actualizar(uow, asignacion.id) == asignacion
        assert repos.donaciones.obtener(uow, lote.donacion_id).lotes == (lote.id,)
        assert repos.solicitudes.obtener(uow, org, clave).huella == "huella"
        lotes, total = repos.lotes.listar_por_donante(uow, "org-espiga", 0, 50)
        assert total >= 1 and lote.id in {lote.id for lote in lotes}
