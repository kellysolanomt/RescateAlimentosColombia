"""DON contra PostgreSQL real: esquema `don`, restricciones e inventario con bloqueo de fila.

Requieren DATABASE_URL (fixture `url_bd`); sin ella se omiten.
"""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal
from threading import Barrier, Event
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from rescate.donations_inventory.adapters.persistence.sql import repositorios_sql
from rescate.donations_inventory.application.consultas import ServicioLotesDonante
from rescate.donations_inventory.application.inventario import ServicioInventario
from rescate.donations_inventory.application.publicacion import (
    ServicioPublicacion,
    SolicitudDonacion,
)
from rescate.donations_inventory.application.puertos import FiltroCatalogo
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
from rescate.shared.contratos.autorizacion import Actor, Perfil
from rescate.shared.contratos.inventario import InventarioInsuficiente
from rescate.shared.fakes import AutorizacionFake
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
    donante = _id("org")  # propio: la base conserva los lotes de otras corridas
    lote = sembrar_lote(motor, cantidad=D("40.5"), donante_id=donante)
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
        lotes, total = repos.lotes.listar_por_donante(uow, donante, 0, 50)
        assert total == 1 and [lote.id for lote in lotes] == [lote.id]


# --- Historia 1 con PostgreSQL (T018) ----------------------------------------------------


def _servicio():

    return ServicioInventario(repositorios_sql().lotes, lambda: AHORA)


def _comprometer(motor, lote_id, reserva, cantidad, clave="k-01"):
    with UnidadDeTrabajoSql(motor) as uow:
        return _servicio().comprometer(uow, lote_id, reserva, D(cantidad), clave)


def _fila_lote(motor, lote_id):
    with motor.connect() as conexion:
        return conexion.execute(
            text("SELECT disponible, comprometida, estado FROM don.lote WHERE id = :id"),
            {"id": lote_id},
        ).one()


def _suma_comprometida(motor, lote_id):
    with motor.connect() as conexion:
        return conexion.execute(
            text(
                "SELECT coalesce(sum(cantidad), 0) FROM don.asignacion "
                "WHERE lote_id = :id AND estado = 'Comprometida'"
            ),
            {"id": lote_id},
        ).scalar_one()


def _asignaciones(motor, reserva):
    with motor.connect() as conexion:
        return conexion.execute(
            text("SELECT count(*) FROM don.asignacion WHERE reserva_id = :r"), {"r": reserva}
        ).scalar_one()


def test_esc_don_09_concurrencia_con_bloqueo_de_fila(motor):
    """ESC-DON-09 @RF-DON-02 @RN-02 — dos conexiones reales, 30 y 20 sobre 40 (SC-001)."""

    lote = sembrar_lote(motor)
    barrera = Barrier(2)

    def intentar(reserva, cantidad):
        barrera.wait()
        try:
            return _comprometer(motor, lote.id, reserva, cantidad, clave=reserva)
        except InventarioInsuficiente as error:
            return error

    with ThreadPoolExecutor(2) as hilos:
        resultados = list(hilos.map(intentar, (_id("R"), _id("R")), (30, 20)))
    assert sum(isinstance(r, InventarioInsuficiente) for r in resultados) == 1
    fila = _fila_lote(motor, lote.id)
    assert fila.disponible + fila.comprometida == 40
    assert fila.disponible in (D(10), D(20))
    assert _suma_comprometida(motor, lote.id) == fila.comprometida  # SC-003


def test_compromisos_concurrentes_con_la_misma_reserva_y_clave(motor):

    lote = sembrar_lote(motor)
    reserva = _id("R")
    barrera = Barrier(2)

    def intentar(_):
        barrera.wait()
        return _comprometer(motor, lote.id, reserva, 10)

    with ThreadPoolExecutor(2) as hilos:
        primera, segunda = hilos.map(intentar, range(2))
    assert primera == segunda
    assert _asignaciones(motor, reserva) == 1
    assert _fila_lote(motor, lote.id).disponible == 30


def test_esc_don_42_reversion_real_en_postgres(motor):
    """ESC-DON-42 @RF-DON-04 @RN-07 — el rollback deshace el consumo y su evento."""
    lote = sembrar_lote(motor, cantidad=D(30))
    asignacion = _comprometer(motor, lote.id, _id("R"), 30)
    with motor.connect() as conexion:
        eventos_antes = conexion.execute(text("SELECT count(*) FROM shared.outbox")).scalar_one()
    with pytest.raises(RuntimeError), UnidadDeTrabajoSql(motor) as uow:
        _servicio().consumir(uow, asignacion.asignacion_id, D(10))
        raise RuntimeError("falla RES después de consumir")
    with motor.connect() as conexion:
        estado, faltante = conexion.execute(
            text(
                "SELECT a.estado, l.faltante FROM don.asignacion a "
                "JOIN don.lote l ON l.id = a.lote_id WHERE a.id = :id"
            ),
            {"id": asignacion.asignacion_id},
        ).one()
        eventos = conexion.execute(text("SELECT count(*) FROM shared.outbox")).scalar_one()
    assert (estado, faltante, eventos) == ("Comprometida", 0, eventos_antes)


def test_reintento_tras_reversion_crea_una_sola_asignacion(motor):
    """Caso borde «caída de PostgreSQL» (ESC-DON-38, parte automatizable)."""
    lote = sembrar_lote(motor)
    reserva = _id("R")
    with pytest.raises(RuntimeError), UnidadDeTrabajoSql(motor) as uow:
        _servicio().comprometer(uow, lote.id, reserva, D(10), "k-01")
        raise RuntimeError("la transacción de RES no se confirmó")
    assert _asignaciones(motor, reserva) == 0
    _comprometer(motor, lote.id, reserva, 10)
    _comprometer(motor, lote.id, reserva, 10)
    assert _asignaciones(motor, reserva) == 1
    assert _fila_lote(motor, lote.id).disponible == 30


def test_lotes_distintos_de_una_donacion_no_se_bloquean(motor):
    """Caso borde de domain.md §6: el bloqueo es por lote, no por donación."""

    repos = repositorios_sql()
    primero = sembrar_lote(motor)
    segundo_id = _id("L")

    with UnidadDeTrabajoSql(motor) as uow:
        repos.lotes.guardar(uow, replace(primero, id=segundo_id))
    tomado, soltar = Event(), Event()

    def retener_primero():
        with UnidadDeTrabajoSql(motor) as uow:
            _servicio().comprometer(uow, primero.id, _id("R"), D(5), "k")
            tomado.set()
            soltar.wait(10)

    with ThreadPoolExecutor(1) as hilo:
        retenido = hilo.submit(retener_primero)
        assert tomado.wait(10)
        _comprometer(motor, segundo_id, _id("R"), 5)  # termina sin esperar al primero
        assert _fila_lote(motor, segundo_id).disponible == 35
        soltar.set()
        retenido.result(10)
    assert _fila_lote(motor, primero.id).disponible == 35


# --- Historia 2 con PostgreSQL -------------------------------------------------------------


def test_publicacion_reintento_y_mis_lotes_en_postgres(motor):

    repos = repositorios_sql()
    donante = Actor("u", _id("org"), Perfil.DONANTE)
    servicio = ServicioPublicacion(
        lambda: UnidadDeTrabajoSql(motor), AutorizacionFake(), repos, lambda: AHORA
    )
    valido = DatosLote(
        "pan",
        "CAT-01",
        D("40.5"),
        "unidad",
        D("0.5"),
        date(2026, 12, 20),
        "duracionMinima",
        datetime(2026, 12, 10, 18, tzinfo=COLOMBIA),
        VentanaRecogida(
            datetime(2026, 12, 10, 8, tzinfo=COLOMBIA), datetime(2026, 12, 10, 18, tzinfo=COLOMBIA)
        ),
        "seco",
        True,
    )
    invalido = replace(valido, unidad="kilos", cantidad=D(-1))
    solicitud = SolicitudDonacion("Cra 1", "Mosquera", (valido, invalido))
    primera = servicio.publicar(donante, "pub-1", solicitud)
    segunda = servicio.publicar(donante, "pub-1", solicitud)
    assert primera.nueva and not segunda.nueva
    assert segunda.lotes == primera.lotes
    pagina = ServicioLotesDonante(
        lambda: UnidadDeTrabajoSql(motor), repos.lotes, lambda: AHORA
    ).listar(donante, 1, 20)
    assert pagina.total == 2
    borrador = next(lote for lote in pagina.lotes if lote.motivos)
    assert set(borrador.motivos) == {"unidad_no_admitida", "cantidad_invalida"}
    assert borrador.cantidad_total == -1  # un Borrador guarda el dato con su motivo


# --- Historia 3 con PostgreSQL -------------------------------------------------------------


class _Transaccion:
    """Unidad de trabajo mínima sobre una transacción que la prueba revierte al final: así
    el catálogo solo ve los lotes de esta prueba, aunque la base guarde los de otras."""

    def __init__(self, conexion):
        self.conexion = conexion


def _lote_catalogo(uow, repos, fecha, *, municipio="Funza", **cambios):
    vispera = datetime(fecha.year, fecha.month, fecha.day - 1, tzinfo=COLOMBIA)
    plazo = cambios.pop("plazo", vispera.replace(hour=18))
    datos = DatosLote(
        "pan",
        cambios.pop("categoria", "CAT-01"),
        cambios.pop("cantidad", D(20)),
        "unidad",
        D("0.5"),
        fecha,
        "vencimiento",
        plazo,
        VentanaRecogida(plazo.replace(hour=8), plazo),
        "seco",
        True,
    )
    donacion_id, lote_id = _id("D"), _id("L")
    lote = crear_lote(
        datos,
        lote_id=lote_id,
        donacion_id=donacion_id,
        donante_id="org-catalogo",
        municipio=municipio,
        ahora=datetime(2030, 3, 1, 7, tzinfo=COLOMBIA),
        declarante="u",
    )
    repos.donaciones.guardar(
        uow,
        Donacion(
            donacion_id,
            "org-catalogo",
            PuntoRecogida("Calle " + lote_id, municipio),
            (lote_id,),
            lote.creado_en,
        ),
    )
    repos.lotes.guardar(uow, lote)
    return lote


def test_catalogo_en_postgres_filtra_ordena_pagina_y_trae_la_direccion(motor):
    """T041: la consulta SQL del catálogo da lo mismo que la de memoria (test_catalogo.py)."""

    repos = repositorios_sql()
    with motor.connect() as conexion, conexion.begin() as transaccion:
        uow = _Transaccion(conexion)
        tarde = _lote_catalogo(uow, repos, date(2030, 3, 6))
        pronto = _lote_catalogo(uow, repos, date(2030, 3, 4), cantidad=D("15.5"))
        _lote_catalogo(uow, repos, date(2030, 3, 5), municipio="Mosquera")
        _lote_catalogo(uow, repos, date(2030, 3, 5), categoria="CAT-02")
        _lote_catalogo(uow, repos, date(2030, 3, 5), categoria="CAT-09")  # Borrador
        _lote_catalogo(uow, repos, date(2030, 3, 5), cantidad=D(8))
        _lote_catalogo(  # plazo cumplido a la hora de la consulta, aunque siga Publicado
            uow, repos, date(2030, 3, 5), plazo=datetime(2030, 3, 1, 12, tzinfo=COLOMBIA)
        )
        agotado = _lote_catalogo(uow, repos, date(2030, 3, 5))
        repos.lotes.guardar(uow, agotado.comprometer(agotado.disponible))

        consulta = datetime(2030, 3, 1, 13, tzinfo=COLOMBIA)
        filtro = FiltroCatalogo("Funza", "CAT-01", D(10))
        entradas, total = repos.lotes.listar_catalogo(uow, consulta, filtro, 0, 20)
        segunda, total_segunda = repos.lotes.listar_catalogo(uow, consulta, filtro, 1, 1)
        sin_filtros, _ = repos.lotes.listar_catalogo(uow, consulta, FiltroCatalogo(), 0, 50)
        transaccion.rollback()

    assert [e.lote.id for e in entradas] == [pronto.id, tarde.id] and total == 2
    assert entradas[0].direccion == "Calle " + pronto.id
    assert entradas[0].lote.disponible == D("15.5")
    assert ([e.lote.id for e in segunda], total_segunda) == ([tarde.id], 2)
    # Sin filtros: 4 de Funza (uno de CAT-02 y otro con 8) y el de Mosquera; no entran el
    # Borrador, el agotado ni el del plazo cumplido.
    assert len(sin_filtros) == 5


# --- Historia 5 con PostgreSQL -------------------------------------------------------------


def test_alerta_al_publicar_y_bandeja_en_postgres(motor):
    """T049: el aviso y AlertaVencimientoEmitida se guardan con la publicación; un segundo
    aviso del mismo lote y tipo no entra (UNIQUE de FR-017)."""

    repos = repositorios_sql()
    donante = Actor("u", _id("org"), Perfil.DONANTE)
    servicio = ServicioPublicacion(
        lambda: UnidadDeTrabajoSql(motor), AutorizacionFake(), repos, lambda: AHORA
    )
    vispera = datetime(2026, 12, 3, 18, tzinfo=COLOMBIA)
    proximo = DatosLote(
        "leche UHT",
        "CAT-06",
        D(12),
        "unidad",
        D(1),
        date(2026, 12, 4),
        "vencimiento",
        vispera,
        VentanaRecogida(vispera.replace(hour=8), vispera),
        "lugar fresco",
        True,
    )
    solicitud = SolicitudDonacion("Cra 1", "Madrid", (proximo,))
    [lote] = servicio.publicar(donante, "pub-1", solicitud).lotes
    assert lote.alerta_vencimiento

    with UnidadDeTrabajoSql(motor) as uow:
        avisos, total = repos.avisos.listar(uow, donante.organizacion_id, 0, 20)
        [aviso] = avisos
        repetido = repos.avisos.agregar(uow, replace(aviso, id=_id("A")))
        alertado = repos.lotes.obtener(uow, lote.lote_id).alertado
    assert total == 1 and not repetido and alertado
    assert (aviso.lote_id, aviso.tipo, aviso.disponible) == (lote.lote_id, "alertaVencimiento", 12)
    with motor.connect() as conexion:
        carga = conexion.execute(
            text(
                "SELECT carga FROM shared.outbox "
                "WHERE tipo = 'AlertaVencimientoEmitida' AND agregado_id = :lote"
            ),
            {"lote": lote.lote_id},
        ).scalar_one()
    assert carga["datos"]["tipoAlerta"] == "alertaVencimiento"
    assert carga["datos"]["donanteId"] == donante.organizacion_id
