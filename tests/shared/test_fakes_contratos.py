"""Los fakes deben comportarse como el contrato; si no, probar contra ellos engaña."""

import threading
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from rescate.shared.api import instalar_http_comun
from rescate.shared.contratos.autorizacion import Accion, Actor, Motivo, Perfil, Resultado
from rescate.shared.contratos.inventario import (
    AsignacionNoComprometida,
    InventarioInsuficiente,
    LoteNoElegible,
    LoteNoEncontrado,
    LoteNoVigente,
)
from rescate.shared.errores import NoAutorizado, NoDisponible
from rescate.shared.fakes import (
    AutorizacionFake,
    InventarioFake,
    OrganizacionFake,
    actor_desde_cabeceras,
)
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria

D = Decimal
RECEPTORA = Actor("U1", "O1", Perfil.RECEPTORA)


class Reloj:
    def __init__(self) -> None:
        self.ahora = datetime(2026, 12, 6, 12, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.ahora


@pytest.fixture
def entorno():
    reloj = Reloj()
    almacen = AlmacenEnMemoria()
    inventario = InventarioFake(reloj)
    inventario.agregar_lote("L1", D(10), donante_id="D1", unidad="kg")
    return inventario, (lambda: UnidadDeTrabajoEnMemoria(almacen)), almacen, reloj


def tipos(almacen):
    return [e.evento.tipo for e in almacen.outbox]


# --- Autorización -------------------------------------------------------------------


def test_autorizacion_local_confia_en_el_perfil_del_actor():
    decision = AutorizacionFake().autorizar(RECEPTORA, Accion.RESERVAR)
    assert decision.resultado is Resultado.PERMITIDO
    decision.exigir()


@pytest.mark.parametrize(
    ("organizaciones", "motivo"),
    [
        ({}, Motivo.SIN_MEMBRESIA),
        ({"O1": OrganizacionFake(Perfil.DONANTE)}, Motivo.PERFIL_INCOMPATIBLE),
        (
            {"O1": OrganizacionFake(Perfil.RECEPTORA, "SUSPENDIDA")},
            Motivo.ORGANIZACION_NO_VERIFICADA,
        ),
    ],
)
def test_autorizacion_denegada_lanza_no_autorizado(organizaciones, motivo):
    decision = AutorizacionFake(organizaciones).autorizar(RECEPTORA, Accion.RESERVAR)
    assert (decision.resultado, decision.motivo) == (Resultado.DENEGADO, motivo)
    with pytest.raises(NoAutorizado) as error:
        decision.exigir()
    assert error.value.codigo == motivo.value.lower()


def test_iam_caido_nunca_equivale_a_permiso():
    autorizacion = AutorizacionFake()
    autorizacion.disponible = False
    with pytest.raises(NoDisponible):
        autorizacion.autorizar(RECEPTORA, Accion.RESERVAR).exigir()


def test_actor_por_cabeceras_solo_con_las_tres_cabeceras():
    app = FastAPI()
    instalar_http_comun(app)

    @app.get("/yo")
    def yo(actor: Actor = Depends(actor_desde_cabeceras)):
        return {"organizacion": actor.organizacion_id, "perfil": actor.perfil}

    cliente = TestClient(app)
    assert cliente.get("/yo").status_code == 401
    respuesta = cliente.get(
        "/yo",
        headers={
            "X-Actor-Usuario": "U1",
            "X-Actor-Organizacion": "O1",
            "X-Actor-Perfil": "receptora",
        },
    )
    assert respuesta.json() == {"organizacion": "O1", "perfil": "RECEPTORA"}


# --- Inventario ---------------------------------------------------------------------


def test_comprometer_descuenta_y_emite_evento(entorno):
    inventario, uow, almacen, _ = entorno
    with uow() as u:
        asignacion = inventario.comprometer(u, "L1", "R1", D(7), "k1")
    assert (asignacion.cantidad, asignacion.unidad, asignacion.donante_id) == (D(7), "kg", "D1")
    assert inventario.lotes["L1"].disponible == D(3)
    assert tipos(almacen) == ["InventarioComprometido"]


def test_comprometer_es_idempotente_por_clave_y_reserva(entorno):
    inventario, uow, _, _ = entorno
    with uow() as u:
        primera = inventario.comprometer(u, "L1", "R1", D(4), "k1")
    with uow() as u:
        repetida = inventario.comprometer(u, "L1", "R1", D(4), "k1")
    assert primera == repetida
    assert inventario.lotes["L1"].disponible == D(6)


def test_no_se_compromete_mas_de_lo_disponible_ni_se_ajusta(entorno):
    inventario, uow, _, _ = entorno
    with pytest.raises(InventarioInsuficiente), uow() as u:
        inventario.comprometer(u, "L1", "R1", D(11), "k1")
    assert inventario.lotes["L1"].disponible == D(10)


def test_lote_inexistente_o_fuera_de_plazo(entorno):
    inventario, uow, _, reloj = entorno
    with pytest.raises(LoteNoEncontrado), uow() as u:
        inventario.comprometer(u, "L9", "R1", D(1), "k1")
    reloj.ahora += timedelta(days=3)
    with pytest.raises(LoteNoElegible), uow() as u:
        inventario.comprometer(u, "L1", "R1", D(1), "k1")


def test_fallo_posterior_en_la_transaccion_revierte_el_compromiso(entorno):
    inventario, uow, almacen, _ = entorno
    with pytest.raises(RuntimeError), uow() as u:
        inventario.comprometer(u, "L1", "R1", D(7), "k1")
        raise RuntimeError("RES falla al guardar la reserva")
    assert inventario.lotes["L1"].disponible == D(10)
    assert inventario.asignaciones == {}
    assert almacen.outbox == []


def test_reservas_concurrentes_solo_una_obtiene_el_saldo(entorno):
    inventario, uow, _, _ = entorno
    resultados, barrera = [], threading.Barrier(2)

    def reservar(reserva_id: str) -> None:
        barrera.wait()
        try:
            with uow() as u:
                inventario.comprometer(u, "L1", reserva_id, D(7), f"k-{reserva_id}")
            resultados.append("ok")
        except InventarioInsuficiente:
            resultados.append("rechazada")

    hilos = [threading.Thread(target=reservar, args=(r,)) for r in ("R1", "R2")]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    assert sorted(resultados) == ["ok", "rechazada"]
    assert inventario.lotes["L1"].disponible == D(3)


def test_liberar_devuelve_al_disponible_si_el_lote_sigue_vigente(entorno):
    inventario, uow, almacen, _ = entorno
    with uow() as u:
        a = inventario.comprometer(u, "L1", "R1", D(10), "k1")
    assert inventario.lotes["L1"].estado == "Agotado"
    with uow() as u:
        resultado = inventario.liberar(u, a.asignacion_id)
    assert resultado.volvio_al_disponible
    assert (inventario.lotes["L1"].disponible, inventario.lotes["L1"].estado) == (
        D(10),
        "Publicado",
    )
    with pytest.raises(AsignacionNoComprometida), uow() as u:
        inventario.liberar(u, a.asignacion_id)
    assert tipos(almacen) == ["InventarioComprometido", "InventarioLiberado"]


def test_liberar_fuera_de_plazo_no_devuelve_unidades(entorno):
    inventario, uow, _, reloj = entorno
    with uow() as u:
        a = inventario.comprometer(u, "L1", "R1", D(4), "k1")
    reloj.ahora += timedelta(days=3)
    with uow() as u:
        assert not inventario.liberar(u, a.asignacion_id).volvio_al_disponible
    assert inventario.lotes["L1"].disponible == D(6)


def test_consumir_parcial_deja_el_faltante_fuera_del_disponible(entorno):
    inventario, uow, almacen, _ = entorno
    with uow() as u:
        a = inventario.comprometer(u, "L1", "R1", D(7), "k1")
    with uow() as u:
        consumo = inventario.consumir(u, a.asignacion_id, D(5))
    assert consumo.cantidad_faltante == D(2)
    assert inventario.lotes["L1"].disponible == D(3)
    assert inventario.lotes["L1"].faltante == D(2)
    assert almacen.outbox[-1].evento.datos["cantidadFaltante"] == D(2)


def test_consumir_exige_lote_vigente(entorno):
    inventario, uow, _, reloj = entorno
    with uow() as u:
        a = inventario.comprometer(u, "L1", "R1", D(7), "k1")
    reloj.ahora += timedelta(days=3)
    with pytest.raises(LoteNoVigente), uow() as u:
        inventario.consumir(u, a.asignacion_id, D(7))
