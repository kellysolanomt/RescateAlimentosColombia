"""Dominio de DON en Python puro: hora de Colombia, vigencia, I-LOT-5, motivos y alerta."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest

from rescate.donations_inventory.domain.donacion import Donacion, PuntoRecogida
from rescate.donations_inventory.domain.lote import (
    Asignacion,
    DatosLote,
    EstadoAsignacion,
    EstadoLote,
    VentanaRecogida,
    crear_lote,
)
from rescate.donations_inventory.domain.tiempo import COLOMBIA, limite_utc
from rescate.shared.errores import DatosInvalidos

D = Decimal
AHORA = datetime(2026, 12, 1, 10, tzinfo=COLOMBIA)


def hora(texto: str) -> datetime:
    return datetime.fromisoformat(texto).replace(tzinfo=COLOMBIA)


def datos(**cambios) -> DatosLote:
    base = DatosLote(
        alimento="pan tajado",
        categoria="CAT-01",
        cantidad=D(40),
        unidad="unidad",
        peso_unitario_kg=D("0.5"),
        fecha_limite=date(2026, 12, 10),
        tipo_fecha="duracionMinima",
        plazo_aprovechamiento=hora("2026-12-08 18:00"),
        ventana=VentanaRecogida(hora("2026-12-08 08:00"), hora("2026-12-08 18:00")),
        conservacion="lugar fresco y seco",
        declaracion_aptitud=True,
    )
    return replace(base, **cambios)


def lote(ahora: datetime = AHORA, **cambios):
    return crear_lote(
        datos(**cambios),
        lote_id="L-01",
        donacion_id="D-01",
        donante_id="org-espiga",
        municipio="Funza",
        ahora=ahora,
        declarante="usuario-espiga",
    )


def i_lot_5(lote_) -> bool:
    return lote_.disponible == (
        lote_.cantidad_total
        - lote_.comprometida
        - lote_.consumida
        - lote_.no_aprovechada
        - lote_.faltante
    )


# --- Tiempo -----------------------------------------------------------------------


def test_limite_utc_es_el_fin_del_dia_en_colombia():
    assert limite_utc(date(2026, 12, 10)) == datetime(2026, 12, 11, 5, tzinfo=UTC)


# --- Publicación (T1, T1′) y motivos (research R3) ---------------------------------


def test_lote_valido_queda_publicado_con_todo_disponible():
    publicado = lote()
    assert publicado.estado is EstadoLote.PUBLICADO
    assert publicado.motivos == ()
    assert publicado.disponible == 40
    assert publicado.publicado_en == AHORA
    assert publicado.declaracion is not None and publicado.declaracion.aceptada_por
    assert i_lot_5(publicado)


@pytest.mark.parametrize(
    ("cambios", "motivo"),
    [
        ({"fecha_limite": date(2026, 11, 30), "tipo_fecha": "vencimiento"}, "fecha_limite_vencida"),
        ({"fecha_limite": date(2026, 11, 28)}, "fecha_limite_vencida"),
        ({"categoria": "Lácteos refrigerados"}, "categoria_no_admitida"),
        ({"plazo_aprovechamiento": hora("2026-12-12 18:00")}, "plazo_posterior_a_fecha_limite"),
        ({"declaracion_aptitud": False}, "declaracion_requerida"),
        ({"unidad": "kilos"}, "unidad_no_admitida"),
        ({"cantidad": D(0)}, "cantidad_invalida"),
        ({"peso_unitario_kg": D("-1")}, "cantidad_invalida"),
        (
            {"ventana": VentanaRecogida(hora("2026-12-08 08:00"), hora("2026-12-08 20:00"))},
            "ventana_invalida",
        ),
        (
            {"ventana": VentanaRecogida(hora("2026-12-08 10:00"), hora("2026-12-08 10:00"))},
            "ventana_invalida",
        ),
    ],
)
def test_lote_invalido_queda_en_borrador_con_su_motivo(cambios, motivo):
    borrador = lote(**cambios)
    assert borrador.estado is EstadoLote.BORRADOR
    assert motivo in borrador.motivos
    assert borrador.publicado_en is None


def test_plazo_ya_cumplido_al_publicar_da_plazo_vencido():
    ahora = hora("2026-12-06 15:00")
    borrador = lote(
        ahora,
        fecha_limite=date(2026, 12, 20),
        plazo_aprovechamiento=hora("2026-12-06 12:00"),
        ventana=VentanaRecogida(hora("2026-12-06 08:00"), hora("2026-12-06 12:00")),
    )
    assert borrador.motivos == ("plazo_vencido",)


def test_unidad_kg_es_admitida():
    assert lote(unidad="kg").estado is EstadoLote.PUBLICADO


def test_se_acumulan_todos_los_motivos():
    borrador = lote(categoria="CAT-99", unidad="kilos", declaracion_aptitud=False)
    assert set(borrador.motivos) == {
        "categoria_no_admitida",
        "unidad_no_admitida",
        "declaracion_requerida",
    }


# --- Vigencia y elegibilidad por la hora (FR-005) ------------------------------------


def test_vigencia_y_elegibilidad_se_calculan_con_la_hora():
    publicado = lote()
    assert publicado.vigente(AHORA) and publicado.elegible(AHORA)
    despues_del_plazo = hora("2026-12-08 18:00")
    assert publicado.estado is EstadoLote.PUBLICADO
    assert not publicado.vigente(despues_del_plazo)
    assert not publicado.elegible(despues_del_plazo)


def test_vigencia_tambien_termina_con_la_fecha_limite():
    publicado = lote(fecha_limite=date(2026, 12, 8), plazo_aprovechamiento=hora("2026-12-08 23:59"))
    publicado = replace(publicado, plazo_aprovechamiento=hora("2026-12-09 06:00"))
    assert publicado.vigente(hora("2026-12-08 23:00"))
    assert not publicado.vigente(hora("2026-12-09 00:00"))


def test_agotado_es_vigente_pero_no_elegible():
    agotado = lote().comprometer(D(40))
    assert agotado.estado is EstadoLote.AGOTADO
    assert agotado.vigente(AHORA) and not agotado.elegible(AHORA)


def test_borrador_nunca_es_vigente():
    assert not lote(unidad="kilos").vigente(AHORA)


# --- Transiciones e I-LOT-5 ----------------------------------------------------------


def test_comprometer_parcial_t3_y_total_t2():
    parcial = lote().comprometer(D(30))
    assert (parcial.estado, parcial.disponible, parcial.comprometida) == (
        EstadoLote.PUBLICADO,
        10,
        30,
    )
    agotado = parcial.comprometer(D(10))
    assert (agotado.estado, agotado.disponible) == (EstadoLote.AGOTADO, 0)
    assert i_lot_5(parcial) and i_lot_5(agotado)


def test_comprometer_mas_del_disponible_no_cambia_nada():
    with pytest.raises(ValueError):
        lote().comprometer(D(41))


def test_liberar_vigente_t4_vuelve_al_disponible_y_a_publicado():
    agotado = lote().comprometer(D(40))
    liberado, volvio = agotado.liberar(D(10), AHORA)
    assert volvio
    assert (liberado.estado, liberado.disponible, liberado.no_aprovechada) == (
        EstadoLote.PUBLICADO,
        10,
        0,
    )
    assert i_lot_5(liberado)


def test_liberar_no_vigente_t8_t12_pasa_a_no_aprovechada():
    comprometido = lote().comprometer(D(30))
    liberado, volvio = comprometido.liberar(D(10), hora("2026-12-09 00:00"))
    assert not volvio
    assert (liberado.estado, liberado.disponible, liberado.no_aprovechada) == (
        EstadoLote.PUBLICADO,
        10,
        10,
    )
    assert i_lot_5(liberado)


def test_consumir_registra_entregado_y_faltante_sin_devolver_al_disponible():
    agotado = lote().comprometer(D(40))
    consumido = agotado.consumir(D(30), D(10))
    assert (consumido.consumida, consumido.faltante, consumido.disponible) == (10, 20, 0)
    assert consumido.comprometida == 10
    assert consumido.estado is EstadoLote.AGOTADO
    assert i_lot_5(consumido)


# --- Alerta al publicar (research R8) ------------------------------------------------


@pytest.mark.parametrize(
    ("tipo", "fecha", "alerta"),
    [
        ("vencimiento", date(2026, 12, 4), True),
        ("duracionMinima", date(2026, 12, 4), True),
        ("estimada", date(2026, 12, 4), False),
        ("vencimiento", date(2026, 12, 10), False),
    ],
)
def test_regla_de_alerta(tipo, fecha, alerta):
    publicado = lote(
        tipo_fecha=tipo,
        fecha_limite=fecha,
        plazo_aprovechamiento=hora("2026-12-03 18:00"),
        ventana=VentanaRecogida(hora("2026-12-03 08:00"), hora("2026-12-03 18:00")),
    )
    assert publicado.estado is EstadoLote.PUBLICADO
    assert publicado.requiere_alerta(AHORA) is alerta


def test_sin_disponible_no_hay_alerta():
    publicado = lote(
        tipo_fecha="vencimiento",
        fecha_limite=date(2026, 12, 4),
        plazo_aprovechamiento=hora("2026-12-03 18:00"),
        ventana=VentanaRecogida(hora("2026-12-03 08:00"), hora("2026-12-03 18:00")),
    )
    assert not publicado.comprometer(D(40)).requiere_alerta(AHORA)


# --- Asignación e idempotencia (I-LOT-7) ---------------------------------------------


def test_asignacion_reconoce_el_reintento_y_el_conflicto():
    asignacion = Asignacion.nueva("A-1", "L-01", "R-01", "k-01", D(30), AHORA)
    assert asignacion.estado is EstadoAsignacion.COMPROMETIDA
    assert asignacion.es_reintento("L-01", D("30.0"))
    assert not asignacion.es_reintento("L-01", D(20))
    assert not asignacion.es_reintento("L-02", D(30))


def test_asignacion_liberada_y_consumida_son_finales():
    asignacion = Asignacion.nueva("A-1", "L-01", "R-01", "k-01", D(30), AHORA)
    liberada = asignacion.liberar(True, AHORA)
    assert (liberada.estado, liberada.volvio_al_disponible) == (EstadoAsignacion.LIBERADA, True)
    consumida = asignacion.consumir(D(10), AHORA)
    assert (consumida.estado, consumida.cantidad_entregada, consumida.cantidad_faltante) == (
        EstadoAsignacion.CONSUMIDA,
        10,
        20,
    )
    assert liberada.cerrada_en == consumida.cerrada_en == AHORA


# --- Donación (I-DON-1) --------------------------------------------------------------


def test_donacion_exige_al_menos_un_lote_y_municipio_del_piloto():
    punto = PuntoRecogida("Cra 10 # 5-20", "Funza")
    with pytest.raises(DatosInvalidos, match="donacion_sin_lotes"):
        Donacion("D-01", "org-espiga", punto, (), AHORA)
    with pytest.raises(DatosInvalidos, match="municipio_no_admitido"):
        PuntoRecogida("Calle 1", "Bogotá")


def test_la_fecha_hora_se_guarda_en_utc():
    assert lote().plazo_aprovechamiento.utcoffset() == timedelta(0)
