"""SC-005: los flujos de RES funcionan con el inventario real de DON en lugar del fake.

Recorre por HTTP lo que prueba tests/reservations_logistics/test_composicion.py (reserva,
reintento, recogida con faltante, confirmación y reversión si falla el outbox) más la
cancelación y la expiración. No se edita nada de RES: `proveer` de DON reemplaza
`deps.inventario` y RES lo usa sin saberlo.
"""

import time
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from rescate.donations_inventory.application.inventario import ServicioInventario
from rescate.donations_inventory.composicion import repositorios
from rescate.donations_inventory.domain.lote import EstadoAsignacion
from rescate.main import create_app
from rescate.shared.bd import crear_motor
from rescate.shared.dependencias import construir
from rescate.shared.migraciones import aplicar
from rescate.shared.uow import UnidadDeTrabajoEnMemoria

from .conftest import Reloj, hora, sembrar

D = Decimal
RECEPTORA = {
    "X-Actor-Usuario": "ana",
    "X-Actor-Organizacion": "fundacion",
    "X-Actor-Perfil": "RECEPTORA",
}
DONANTE = {
    "X-Actor-Usuario": "luis",
    "X-Actor-Organizacion": "org-espiga",
    "X-Actor-Perfil": "DONANTE",
}


class Sistema:
    def __init__(self, cfg, motor=None):
        self.reloj = Reloj()
        self.deps = construir(cfg, motor)
        self.deps.reloj = self.reloj
        self.app = create_app(cfg, self.deps)
        self.repos = repositorios(self.deps)
        self.eventos = []
        self.deps.bus.suscribir("*", self.eventos.append)

    def sembrar(self, **cambios):
        return sembrar(self.repos, self.deps.unidad_de_trabajo, **cambios)

    def lote(self, lote_id):
        with self.deps.unidad_de_trabajo() as uow:
            return self.repos.lotes.obtener(uow, lote_id)

    def asignacion(self, asignacion_id):
        with self.deps.unidad_de_trabajo() as uow:
            return self.repos.lotes.obtener_asignacion_para_actualizar(uow, asignacion_id)

    def tipos(self, lote_id):
        """Eventos del lote: en PostgreSQL el outbox también trae los de otras pruebas."""
        self.deps.publicador.publicar_pendientes()
        return [e.tipo for e in self.eventos if e.datos.get("loteId") == lote_id]


def post(cliente, ruta, clave, cuerpo, actor):
    return cliente.post(ruta, headers={**actor, "Idempotency-Key": clave}, json=cuerpo)


def _flujo_completo(sistema):
    assert isinstance(sistema.deps.inventario, ServicioInventario)
    lote = sistema.sembrar()
    with TestClient(sistema.app) as cliente:
        solicitud = {"loteId": lote.id, "cantidad": "30"}
        creada = post(cliente, "/reservas", "crear-" + lote.id, solicitud, RECEPTORA)
        assert creada.status_code == 201, creada.text
        reserva = creada.json()
        codigo = reserva.pop("codigo")
        assert reserva["unidad"] == "unidad"
        assert sistema.lote(lote.id).disponible == 10
        assert sistema.lote(lote.id).comprometida == 30

        repetida = post(cliente, "/reservas", "crear-" + lote.id, solicitud, RECEPTORA)
        assert repetida.status_code == 200 and repetida.json() == reserva
        assert sistema.lote(lote.id).disponible == 10

        excedida = post(
            cliente,
            "/reservas",
            "otra-" + lote.id,
            {"loteId": lote.id, "cantidad": "11"},
            RECEPTORA,
        )
        assert excedida.status_code == 409
        assert excedida.json()["codigo"] == "inventario_insuficiente"

        sistema.reloj.ahora = hora("2026-12-08 08:10")  # dentro de la ventana de recogida
        ruta = "/reservas/" + reserva["reservaId"]
        recogida = post(
            cliente,
            ruta + "/recogidas",
            "recoger-" + lote.id,
            {"codigo": codigo, "cantidadEntregada": "10", "condicionesConfirmadas": True},
            DONANTE,
        )
        assert recogida.status_code == 200, recogida.text
        assert recogida.json()["cantidadFaltante"] == "20"
        confirmada = post(
            cliente,
            ruta + "/confirmaciones",
            "confirmar-" + lote.id,
            {"cantidadRecibida": "10", "costoTransporte": "0", "versionAvisoAceptada": "v1"},
            RECEPTORA,
        )
        assert confirmada.status_code == 200, confirmada.text
        assert confirmada.json()["estado"] == "cerrada"

    despues = sistema.lote(lote.id)
    assert (despues.consumida, despues.faltante, despues.comprometida) == (10, 20, 0)
    assert despues.disponible == 10
    tipos = sistema.tipos(lote.id)
    assert tipos.count("InventarioComprometido") == 1
    assert tipos.count("InventarioConsumido") == 1
    assert {"ReservaCreada", "RecogidaRegistrada", "RecepcionConfirmada"} <= set(tipos)


def test_flujo_de_res_con_inventario_real_en_memoria(cfg):
    _flujo_completo(Sistema(cfg))


@pytest.mark.integracion
def test_flujo_de_res_con_inventario_real_en_postgres(cfg, url_bd):
    cfg.database_url = url_bd
    motor = crear_motor(cfg)
    try:
        aplicar(motor)
        _flujo_completo(Sistema(cfg, motor))
    finally:
        motor.dispose()


def test_cancelacion_devuelve_al_disponible(cfg):
    sistema = Sistema(cfg)
    lote = sistema.sembrar()
    with TestClient(sistema.app) as cliente:
        reserva = post(
            cliente, "/reservas", "c-1", {"loteId": lote.id, "cantidad": "10"}, RECEPTORA
        ).json()
        assert sistema.lote(lote.id).disponible == 30
        cancelada = post(
            cliente, f"/reservas/{reserva['reservaId']}/cancelaciones", "c-2", None, RECEPTORA
        )
        assert cancelada.status_code == 200, cancelada.text
    assert sistema.lote(lote.id).disponible == 40
    assert sistema.tipos(lote.id).count("InventarioLiberado") == 1


def test_expiracion_devuelve_al_disponible(cfg):
    sistema = Sistema(cfg)
    lote = sistema.sembrar()
    with TestClient(sistema.app) as cliente:
        creada = post(cliente, "/reservas", "e-1", {"loteId": lote.id, "cantidad": "10"}, RECEPTORA)
        assert creada.status_code == 201, creada.text
    sistema.reloj.ahora = hora("2026-12-08 09:00")  # la reserva venció a las 08:30
    with TestClient(sistema.app):  # el ciclo de vida de RES expira al arrancar
        limite = time.monotonic() + 5
        while sistema.lote(lote.id).disponible != 40 and time.monotonic() < limite:
            time.sleep(0.05)
    assert sistema.lote(lote.id).disponible == 40
    assert "InventarioLiberado" in sistema.tipos(lote.id)


def test_fallo_del_outbox_revierte_la_recogida_en_don(cfg, monkeypatch):
    sistema = Sistema(cfg)
    lote = sistema.sembrar()
    registrar = UnidadDeTrabajoEnMemoria.registrar_evento

    def fallar_en_recogida(uow, evento):
        if evento.tipo == "RecogidaRegistrada":
            raise RuntimeError("Fallo controlado al encolar")
        registrar(uow, evento)

    with TestClient(sistema.app) as cliente:
        reserva = post(
            cliente, "/reservas", "f-1", {"loteId": lote.id, "cantidad": "30"}, RECEPTORA
        ).json()
        sistema.reloj.ahora = hora("2026-12-08 08:10")
        ruta = f"/reservas/{reserva['reservaId']}/recogidas"
        entrega = {
            "codigo": reserva["codigo"],
            "cantidadEntregada": "10",
            "condicionesConfirmadas": True,
        }
        with monkeypatch.context() as cambios:
            cambios.setattr(UnidadDeTrabajoEnMemoria, "registrar_evento", fallar_en_recogida)
            fallida = post(cliente, ruta, "f-2", entrega, DONANTE)
        assert fallida.status_code == 500
        despues = sistema.lote(lote.id)
        assert (despues.faltante, despues.comprometida) == (0, 30)
        reintento = post(cliente, ruta, "f-2", entrega, DONANTE)
        assert reintento.status_code == 200, reintento.text
    assert sistema.lote(lote.id).faltante == 20
    tipos = sistema.tipos(lote.id)
    assert tipos.count("InventarioConsumido") == 1
    [consumo] = [e for e in sistema.eventos if e.tipo == "InventarioConsumido"]
    assert sistema.asignacion(consumo.datos["asignacionId"]).estado is EstadoAsignacion.CONSUMIDA
