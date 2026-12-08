"""Historia 1: GestionInventario real con la unidad de trabajo en memoria (RF-DON-02..04).

Cada prueba comprueba además I-LOT-5 (SC-003) y cuántos eventos quedaron (SC-002, SC-004).
"""

from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier

import pytest

from rescate.donations_inventory.domain.lote import (
    EstadoAsignacion,
    EstadoLote,
    VentanaRecogida,
)
from rescate.shared.contratos.inventario import (
    AsignacionNoComprometida,
    AsignacionNoEncontrada,
    InventarioInsuficiente,
    LoteNoElegible,
    LoteNoEncontrado,
    LoteNoVigente,
)
from rescate.shared.errores import Conflicto, DatosInvalidos, ErrorNegocio

from .conftest import hora

D = Decimal


def i_lot_5(lote) -> bool:
    return (
        lote.disponible
        == (
            lote.cantidad_total
            - lote.comprometida
            - lote.consumida
            - lote.no_aprovechada
            - lote.faltante
        )
        and lote.disponible >= 0
    )


def comprometer(mem, lote_id, reserva, cantidad, clave="k-01"):
    with mem.uow() as u:
        return mem.inventario.comprometer(u, lote_id, reserva, D(cantidad), clave)


def liberar(mem, asignacion_id):
    with mem.uow() as u:
        return mem.inventario.liberar(u, asignacion_id)


def consumir(mem, asignacion_id, entregada):
    with mem.uow() as u:
        return mem.inventario.consumir(u, asignacion_id, D(entregada))


# --- comprometer (RF-DON-02) --------------------------------------------------------


def test_esc_don_08_compromiso_parcial(mem):
    """ESC-DON-08 @RF-DON-02 @RN-02 @RN-08 — compromiso parcial de un lote."""
    lote = mem.sembrar()
    asignacion = comprometer(mem, lote.id, "R-01", 30)
    assert (asignacion.lote_id, asignacion.reserva_id, asignacion.cantidad) == (lote.id, "R-01", 30)
    assert asignacion.asignacion_id
    assert (asignacion.donante_id, asignacion.unidad) == ("org-espiga", "unidad")
    assert (asignacion.inicio_recogida, asignacion.fin_recogida) == (
        hora("2026-12-08 08:00"),
        hora("2026-12-08 18:00"),
    )
    assert asignacion.plazo_aprovechamiento == hora("2026-12-08 18:00")
    despues = mem.lote(lote.id)
    assert (despues.estado, despues.disponible) == (EstadoLote.PUBLICADO, 10)
    assert i_lot_5(despues)
    [evento] = mem.eventos("InventarioComprometido")
    assert evento.contexto == "DON" and evento.agregado_id == lote.id
    assert evento.actor_id is None
    assert dict(evento.datos) == {
        "loteId": lote.id,
        "asignacionId": asignacion.asignacion_id,
        "reservaId": "R-01",
        "cantidad": D(30),
        "unidad": "unidad",
        "disponibleRestante": D(10),
        "donanteId": "org-espiga",
        "estadoNuevo": "Publicado",
    }


def test_esc_don_09_compromisos_concurrentes_que_superan_el_disponible(mem):
    """ESC-DON-09 @RF-DON-02 @RN-02 — compromisos concurrentes (memoria, dos hilos)."""
    lote = mem.sembrar()
    barrera = Barrier(2)

    def intentar(reserva, cantidad):
        barrera.wait()
        try:
            return comprometer(mem, lote.id, reserva, cantidad, clave=reserva)
        except InventarioInsuficiente as error:
            return error

    with ThreadPoolExecutor(2) as hilos:
        resultados = list(hilos.map(intentar, ("R-02", "R-03"), (30, 20)))
    rechazos = [r for r in resultados if isinstance(r, InventarioInsuficiente)]
    assert len(rechazos) == 1
    assert rechazos[0].codigo == "inventario_insuficiente"
    despues = mem.lote(lote.id)
    assert despues.disponible + despues.comprometida == 40
    assert despues.disponible in (D(10), D(20))  # nunca se ajusta solo
    assert len(mem.eventos("InventarioComprometido")) == 1


def test_esc_don_10_un_compromiso_que_agota_el_lote(mem):
    """ESC-DON-10 @RF-DON-02 @RN-02 — el lote pasa a Agotado (T2)."""
    lote = mem.sembrar()
    comprometer(mem, lote.id, "R-04", 40)
    despues = mem.lote(lote.id)
    assert (despues.estado, despues.disponible) == (EstadoLote.AGOTADO, 0)
    assert mem.eventos("InventarioComprometido")[0].datos["estadoNuevo"] == "Agotado"
    assert i_lot_5(despues)


def test_esc_don_11_no_se_compromete_un_lote_con_el_plazo_cumplido(mem):
    """ESC-DON-11 @RF-DON-02 @RN-05 — elegibilidad por la hora, no por el estado guardado."""
    lote = mem.sembrar(
        ahora=hora("2026-11-30 08:00"),
        plazo_aprovechamiento=hora("2026-12-01 09:00"),
        ventana=VentanaRecogida(hora("2026-11-30 10:00"), hora("2026-12-01 09:00")),
    )
    assert lote.estado is EstadoLote.PUBLICADO
    with pytest.raises(LoteNoElegible) as error:
        comprometer(mem, lote.id, "R-05", 10)
    assert error.value.codigo == "lote_no_elegible"
    despues = mem.lote(lote.id)
    assert despues.estado is EstadoLote.PUBLICADO  # el estado guardado no cambió
    assert not despues.elegible(mem.reloj())
    assert mem.eventos() == []


def test_esc_don_12_reintento_con_la_misma_clave(mem):
    """ESC-DON-12 @RF-DON-02 @RN-07 — devuelve la misma asignación sin otro evento."""
    lote = mem.sembrar()
    primera = comprometer(mem, lote.id, "R-01", 30)
    segunda = comprometer(mem, lote.id, "R-01", "30.0")
    assert segunda == primera
    assert mem.lote(lote.id).disponible == 10
    assert len(mem.eventos("InventarioComprometido")) == 1


def test_esc_don_13_reutilizacion_de_la_clave_con_otra_cantidad(mem):
    """ESC-DON-13 @RF-DON-02 @RN-07 — conflicto clave_idempotencia_reutilizada."""
    lote = mem.sembrar()
    otro = mem.sembrar()
    comprometer(mem, lote.id, "R-01", 30)
    for lote_id, cantidad in ((lote.id, 20), (otro.id, 30)):
        with pytest.raises(Conflicto) as error:
            comprometer(mem, lote_id, "R-01", cantidad)
        assert error.value.codigo == "clave_idempotencia_reutilizada"
    assert mem.lote(lote.id).disponible == 10
    assert mem.lote(otro.id).disponible == 40
    assert len(mem.eventos("InventarioComprometido")) == 1


def test_esc_don_54_la_misma_clave_con_otra_reserva(mem):
    """ESC-DON-54 @RF-DON-02 — la misma clave con otra reserva es otra asignación."""
    lote = mem.sembrar()
    primera = comprometer(mem, lote.id, "R-01", 30)
    segunda = comprometer(mem, lote.id, "R-02", 5)
    assert segunda.asignacion_id != primera.asignacion_id
    assert (segunda.reserva_id, segunda.cantidad) == ("R-02", 5)
    assert mem.lote(lote.id).disponible == 5
    assert len(mem.eventos("InventarioComprometido")) == 2


def test_comprometer_rechaza_lote_inexistente_y_cantidad_invalida(mem):
    lote = mem.sembrar()
    with pytest.raises(LoteNoEncontrado):
        comprometer(mem, "no-existe", "R-01", 1)
    for cantidad in (0, -3):
        with pytest.raises(DatosInvalidos, match="cantidad_invalida"):
            comprometer(mem, lote.id, "R-01", cantidad, clave=f"c{cantidad}")
    assert mem.lote(lote.id).disponible == 40
    assert mem.eventos() == []


def test_comprometer_sigue_el_orden_de_validacion_del_contrato(mem):
    """La clave reutilizada se detecta antes que el lote inexistente (contracts/puertos.md)."""
    lote = mem.sembrar()
    comprometer(mem, lote.id, "R-01", 10)
    with pytest.raises(Conflicto) as error:
        comprometer(mem, "no-existe", "R-01", 10)
    assert error.value.codigo == "clave_idempotencia_reutilizada"
    agotado = mem.sembrar(cantidad=D(5))
    comprometer(mem, agotado.id, "R-09", 5, clave="otra")
    with pytest.raises(LoteNoElegible):  # Agotado: no elegible antes que cantidad inválida
        comprometer(mem, agotado.id, "R-10", 0, clave="x")


def test_comprometer_borrador_no_es_elegible(mem):
    borrador = mem.sembrar(unidad="kilos")
    with pytest.raises(LoteNoElegible):
        comprometer(mem, borrador.id, "R-01", 1)


# --- liberar (RF-DON-03) ------------------------------------------------------------


def test_esc_don_14_liberar_en_lote_agotado_vigente(mem):
    """ESC-DON-14 @RF-DON-03 @RN-04 @RN-08 — vuelve al disponible y a Publicado (T4)."""
    lote = mem.sembrar(cantidad=D(10))
    asignacion = comprometer(mem, lote.id, "R-01", 10)
    assert mem.lote(lote.id).estado is EstadoLote.AGOTADO
    resultado = liberar(mem, asignacion.asignacion_id)
    assert resultado.volvio_al_disponible and resultado.cantidad == 10
    despues = mem.lote(lote.id)
    assert (despues.estado, despues.disponible) == (EstadoLote.PUBLICADO, 10)
    assert i_lot_5(despues)
    with mem.uow() as u:
        guardada = mem.repos.lotes.obtener_asignacion_para_actualizar(u, asignacion.asignacion_id)
    assert guardada.estado is EstadoAsignacion.LIBERADA and guardada.volvio_al_disponible
    [evento] = mem.eventos("InventarioLiberado")
    assert evento.datos["volvioAlDisponible"] is True
    assert evento.datos["estadoNuevo"] == "Publicado"
    assert evento.datos["donanteId"] == "org-espiga"


def test_esc_don_15_liberar_con_el_plazo_cumplido(mem):
    """ESC-DON-15 @RF-DON-03 @RN-04 — en E2 «Cerrado» es el lote no vigente por la hora."""
    lote = mem.sembrar(cantidad=D(15))
    asignacion = comprometer(mem, lote.id, "R-01", 10)
    mem.reloj.ahora = hora("2026-12-09 10:00")  # plazo cumplido, fecha límite aún no
    resultado = liberar(mem, asignacion.asignacion_id)
    assert not resultado.volvio_al_disponible
    despues = mem.lote(lote.id)
    assert (despues.disponible, despues.no_aprovechada) == (5, 10)
    assert despues.estado is EstadoLote.PUBLICADO  # sin cambio de estado guardado
    assert i_lot_5(despues)
    assert mem.eventos("InventarioLiberado")[0].datos["volvioAlDisponible"] is False


def test_esc_don_16_liberar_con_la_fecha_limite_pasada(mem):
    """ESC-DON-16 @RF-DON-03 @RN-04 — en E2 «Vencido» es la fecha límite cumplida."""
    lote = mem.sembrar(cantidad=D(10))
    asignacion = comprometer(mem, lote.id, "R-01", 10)
    mem.reloj.ahora = hora("2026-12-11 00:00")
    liberar(mem, asignacion.asignacion_id)
    despues = mem.lote(lote.id)
    assert (despues.estado, despues.no_aprovechada, despues.disponible) == (
        EstadoLote.AGOTADO,
        10,
        0,
    )
    assert i_lot_5(despues)


def test_esc_don_17_liberacion_repetida(mem):
    """ESC-DON-17 @RF-DON-03 @RN-07 — asignacion_no_comprometida sin nuevo evento."""
    lote = mem.sembrar(cantidad=D(10))
    asignacion = comprometer(mem, lote.id, "R-01", 10)
    liberar(mem, asignacion.asignacion_id)
    with pytest.raises(AsignacionNoComprometida) as error:
        liberar(mem, asignacion.asignacion_id)
    assert error.value.codigo == "asignacion_no_comprometida"
    assert mem.lote(lote.id).disponible == 10
    assert len(mem.eventos("InventarioLiberado")) == 1


def test_liberar_y_consumir_asignacion_inexistente(mem):
    with pytest.raises(AsignacionNoEncontrada):
        liberar(mem, "no-existe")
    with pytest.raises(AsignacionNoEncontrada):
        consumir(mem, "no-existe", 1)


# --- consumir (RF-DON-04) -----------------------------------------------------------


def test_esc_don_18_consumo_completo(mem):
    """ESC-DON-18 @RF-DON-04 @RN-08 — la asignación queda Consumida."""
    lote = mem.sembrar()
    asignacion = comprometer(mem, lote.id, "R-01", 30)
    resultado = consumir(mem, asignacion.asignacion_id, 30)
    assert (resultado.cantidad_entregada, resultado.cantidad_faltante) == (30, 0)
    despues = mem.lote(lote.id)
    assert (despues.consumida, despues.faltante, despues.disponible) == (30, 0, 10)
    assert i_lot_5(despues)
    with mem.uow() as u:
        guardada = mem.repos.lotes.obtener_asignacion_para_actualizar(u, asignacion.asignacion_id)
    assert guardada.estado is EstadoAsignacion.CONSUMIDA
    assert guardada.cantidad_entregada == 30
    [evento] = mem.eventos("InventarioConsumido")
    assert evento.datos["cantidadEntregada"] == 30 and evento.datos["cantidadFaltante"] == 0


def test_esc_don_19_no_se_consume_una_asignacion_liberada(mem):
    """ESC-DON-19 @RF-DON-04 @RN-07 — conflicto y cantidades sin cambio."""
    lote = mem.sembrar()
    asignacion = comprometer(mem, lote.id, "R-01", 30)
    liberar(mem, asignacion.asignacion_id)
    antes = mem.lote(lote.id)
    with pytest.raises(AsignacionNoComprometida):
        consumir(mem, asignacion.asignacion_id, 30)
    assert mem.lote(lote.id) == antes
    assert mem.eventos("InventarioConsumido") == []


def test_esc_don_20_no_se_consume_mas_de_lo_comprometido(mem):
    """ESC-DON-20 @RF-DON-04 @RN-07 — la asignación sigue Comprometida."""
    lote = mem.sembrar()
    asignacion = comprometer(mem, lote.id, "R-01", 30)
    for entregada in (35, 0, -1):
        with pytest.raises(DatosInvalidos, match="cantidad_invalida"):
            consumir(mem, asignacion.asignacion_id, entregada)
    with mem.uow() as u:
        guardada = mem.repos.lotes.obtener_asignacion_para_actualizar(u, asignacion.asignacion_id)
    assert (guardada.estado, guardada.cantidad) == (EstadoAsignacion.COMPROMETIDA, 30)
    assert mem.eventos("InventarioConsumido") == []


def test_esc_don_41_recogida_parcial(mem):
    """ESC-DON-41 @RF-DON-04 @RN-07 @RN-08 — el faltante no vuelve al disponible (I-LOT-9)."""
    lote = mem.sembrar(cantidad=D(30))
    asignacion = comprometer(mem, lote.id, "R-06", 30)
    consumir(mem, asignacion.asignacion_id, 10)
    despues = mem.lote(lote.id)
    assert (despues.faltante, despues.no_aprovechada, despues.disponible) == (20, 0, 0)
    assert despues.estado is EstadoLote.AGOTADO
    assert i_lot_5(despues)
    [evento] = mem.eventos("InventarioConsumido")
    assert (evento.datos["cantidadEntregada"], evento.datos["cantidadFaltante"]) == (10, 20)


def test_esc_don_42_se_revierte_si_falla_quien_llama(mem):
    """ESC-DON-42 @RF-DON-04 @RN-07 — todo o nada con la transacción de RES."""
    lote = mem.sembrar(cantidad=D(30))
    asignacion = comprometer(mem, lote.id, "R-07", 30)
    eventos_antes = len(mem.eventos())
    with pytest.raises(RuntimeError), mem.uow() as u:
        mem.inventario.consumir(u, asignacion.asignacion_id, D(10))
        raise RuntimeError("falla el registro de la recogida en RES")
    with mem.uow() as u:
        guardada = mem.repos.lotes.obtener_asignacion_para_actualizar(u, asignacion.asignacion_id)
    assert (guardada.estado, guardada.cantidad) == (EstadoAsignacion.COMPROMETIDA, 30)
    despues = mem.lote(lote.id)
    assert (despues.faltante, despues.estado) == (0, EstadoLote.AGOTADO)
    assert len(mem.eventos()) == eventos_antes


def test_consumir_exige_lote_vigente(mem):
    lote = mem.sembrar()
    asignacion = comprometer(mem, lote.id, "R-01", 30)
    mem.reloj.ahora = hora("2026-12-09 10:00")
    with pytest.raises(LoteNoVigente):
        consumir(mem, asignacion.asignacion_id, 10)


def test_agotado_vigente_admite_consumir(mem):
    lote = mem.sembrar(cantidad=D(30))
    asignacion = comprometer(mem, lote.id, "R-01", 30)
    consumir(mem, asignacion.asignacion_id, 30)
    assert mem.lote(lote.id).consumida == 30


def test_ningun_error_de_inventario_deja_eventos(mem):
    lote = mem.sembrar(cantidad=D(10))
    for intento in (
        lambda: comprometer(mem, lote.id, "R-01", 11),
        lambda: comprometer(mem, "x", "R-02", 1),
        lambda: liberar(mem, "x"),
    ):
        with pytest.raises(ErrorNegocio):
            intento()
    assert mem.eventos() == []
