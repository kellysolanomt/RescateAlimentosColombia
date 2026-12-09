from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from threading import Barrier, Lock

import pytest

from rescate.reservations_logistics.application.service import (
    Asignacion,
    ServicioReservas,
)
from rescate.shared.contratos.autorizacion import Actor, Perfil
from rescate.shared.errores import Conflicto, ErrorNegocio

D = Decimal
RECEPTORA = Actor("ana", "receptora", Perfil.RECEPTORA)
DONANTE = Actor("luis", "donante", Perfil.DONANTE)


class InventarioDePrueba:
    def __init__(self):
        self.saldo = D(40)
        self.reservas = {}
        self.reintentos = {}
        self.eventos = []
        self.faltante = D(0)
        self.lock = Lock()
        self.ahora = datetime(2026, 12, 5, 15, tzinfo=UTC)
        self.espera_ventana = timedelta(0)
        self.falla_evento = False

    @contextmanager
    def transaccion(self):
        with self.lock:
            campos = ("saldo", "reservas", "reintentos", "eventos", "faltante")
            antes = {campo: deepcopy(getattr(self, campo)) for campo in campos}
            try:
                yield self
            except Exception:
                for campo, valor in antes.items():
                    setattr(self, campo, valor)
                raise

    def leer_reserva(self, reserva_id):
        return self.reservas[reserva_id]

    def guardar(self, reserva):
        self.reservas[reserva.id] = reserva

    def leer_reintento(self, alcance):
        return self.reintentos.get(alcance)

    def guardar_reintento(self, alcance, solicitud, resultado):
        self.reintentos[alcance] = solicitud, resultado

    def comprometer(self, lote, reserva_id, cantidad, clave):
        if cantidad > self.saldo:
            raise Conflicto("saldo_insuficiente")
        self.saldo -= cantidad
        return Asignacion(
            reserva_id,
            "donante",
            "pan",
            self.ahora + self.espera_ventana,
            self.ahora + self.espera_ventana + timedelta(hours=1),
            self.ahora + self.espera_ventana + timedelta(hours=2),
        )

    def liberar(self, asignacion_id):
        self.saldo += self.reservas[asignacion_id].cantidad

    def consumir(self, asignacion_id, entregada):
        self.faltante += self.reservas[asignacion_id].cantidad - entregada

    def emitir(self, evento):
        if self.falla_evento:
            raise RuntimeError("outbox caído")
        self.eventos.append({"tipo": evento.tipo, **evento.datos})


@pytest.fixture
def sistema():
    db = InventarioDePrueba()
    secuencia = iter(("codigo-1", "codigo-2", "codigo-3"))
    service = ServicioReservas(
        db.transaccion,
        lambda actor, _operacion, _referencia, **_: actor.organizacion_id != "sin-verificar",
        lambda: db.ahora,
        lambda: next(secuencia),
        timedelta(minutes=30),
        lambda: "v1",
    )
    return db, service


def test_reserva_parcial_y_reintento(sistema):
    db, service = sistema
    reserva, codigo = service.crear(RECEPTORA, "r", "lote", D(30))
    assert service.crear(RECEPTORA, "r", "lote", D(30)) == (reserva, None)
    assert db.saldo == 10
    assert [evento["tipo"] for evento in db.eventos] == ["ReservaCreada"]
    with pytest.raises(ErrorNegocio, match="conflicto_idempotencia"):
        service.crear(RECEPTORA, "r", "lote", D(29))


def test_autorizacion_precede_al_compromiso(sistema):
    db, service = sistema
    with pytest.raises(ErrorNegocio, match="actor_no_habilitado"):
        service.crear(Actor("x", "sin-verificar", Perfil.RECEPTORA), "r", "lote", D(30))
    assert db.saldo == 40 and db.eventos == []


def test_concurrencia_no_sobrevende(sistema):
    db, service = sistema
    db.saldo = D(10)
    barrera = Barrier(2)

    def reservar(n):
        barrera.wait(timeout=5)
        try:
            service.crear(Actor(str(n), str(n), Perfil.RECEPTORA), "r", "lote", D(7))
            return "confirmada"
        except ErrorNegocio as exc:
            return str(exc)

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(reservar, (1, 2))) == ["confirmada", "saldo_insuficiente"]
    assert db.saldo == 3 and len(db.eventos) == 1


@pytest.mark.parametrize("operacion", ["cancelar", "expirar"])
def test_libera_una_sola_vez(sistema, operacion):
    db, service = sistema
    reserva, codigo = service.crear(RECEPTORA, "r", "lote", D(6))
    if operacion == "expirar":
        db.ahora = reserva.vence

        def aplicar():
            return service.expirar(reserva.id)
    else:

        def aplicar():
            return service.cancelar(RECEPTORA, "c", reserva.id)

    assert aplicar() == aplicar()
    assert db.saldo == 40 and len(db.eventos) == 2


def test_recogida_parcial_y_recepcion_idempotente(sistema):
    db, service = sistema
    reserva, codigo = service.crear(RECEPTORA, "r", "lote", D(30))
    recogida = service.recoger(DONANTE, "g", reserva.id, codigo, D(10), True)
    assert recogida.codigo_hash is None
    assert db.saldo == 10 and db.faltante == 20
    assert db.eventos[-1]["cantidadFaltante"] == 20
    assert "codigo" not in db.eventos[-1]
    args = (RECEPTORA, "f", reserva.id, D(9), D(0), "v1", ("faltante", "Faltó uno"))
    assert service.confirmar(*args) == service.confirmar(*args)
    evento = db.eventos[-1]
    assert len(db.eventos) == 3 and evento["tipo"] == "RecepcionConfirmada"
    assert evento["costoTransporte"] == 0
    assert evento["avisoResponsabilidad"]["actorId"] == "ana"


def test_rechazos_en_recogida_y_recepcion(sistema):
    db, service = sistema
    reserva, codigo = service.crear(RECEPTORA, "r", "lote", D(6))
    with pytest.raises(ErrorNegocio, match="recogida_requerida"):
        service.confirmar(RECEPTORA, "f", reserva.id, D(6), D(0), "v1")
    with pytest.raises(ErrorNegocio, match="recogida_invalida"):
        service.recoger(DONANTE, "g", reserva.id, "incorrecto", D(6), True)
    service.recoger(DONANTE, "g", reserva.id, codigo, D(6), True)
    with pytest.raises(ErrorNegocio, match="aviso_no_aceptado"):
        service.confirmar(RECEPTORA, "f", reserva.id, D(6), D(0), "")
    with pytest.raises(ErrorNegocio, match="novedad_requerida"):
        service.confirmar(RECEPTORA, "f", reserva.id, D(5), D(0), "v1")
    assert db.reservas[reserva.id].estado == "recogida"
    assert len(db.eventos) == 2


def test_solo_las_organizaciones_titulares_pueden_recoger_y_confirmar(sistema):
    db, service = sistema
    reserva, codigo = service.crear(RECEPTORA, "r", "lote", D(30))
    otra_organizacion = Actor("eva", "otra-organizacion", Perfil.RECEPTORA)

    with pytest.raises(ErrorNegocio, match="actor_no_titular"):
        service.recoger(otra_organizacion, "g", reserva.id, codigo, D(10), True)
    assert db.reservas[reserva.id] == reserva
    assert db.faltante == 0 and len(db.eventos) == 1

    recogida = service.recoger(DONANTE, "g", reserva.id, codigo, D(10), True)
    with pytest.raises(ErrorNegocio, match="actor_no_titular"):
        service.confirmar(otra_organizacion, "f", reserva.id, D(10), D(0), "v1")
    assert db.reservas[reserva.id] == recogida
    assert db.faltante == 20 and len(db.eventos) == 2

    cerrada = service.confirmar(RECEPTORA, "f", reserva.id, D(10), D(0), "v1")
    assert cerrada.estado == "cerrada"
    assert db.eventos[-1]["tipo"] == "RecepcionConfirmada"


def test_fallo_al_registrar_evento_revierte_inventario(sistema):
    db, service = sistema
    db.falla_evento = True
    with pytest.raises(RuntimeError, match="outbox"):
        service.crear(RECEPTORA, "r", "lote", D(30))
    assert db.saldo == 40 and not db.reservas and not db.reintentos


def test_flujo_http_y_contrato(sistema):
    fastapi = pytest.importorskip("fastapi")
    testclient = pytest.importorskip("fastapi.testclient")
    from json import loads
    from pathlib import Path
    from runpy import run_path

    from rescate.reservations_logistics.adapters.api import crear_router

    db, servicio = sistema
    app = fastapi.FastAPI()

    def actor(organizacion: str = fastapi.Header()):
        return {DONANTE.organizacion_id: DONANTE, RECEPTORA.organizacion_id: RECEPTORA}[
            organizacion
        ]

    app.include_router(crear_router(servicio, actor))
    with testclient.TestClient(app) as client:

        def post(ruta, clave, organizacion, datos):
            return client.post(
                ruta,
                headers={"Idempotency-Key": clave, "organizacion": organizacion},
                json=datos,
            )

        datos = {"loteId": "lote", "cantidad": 30}
        reserva = post("/reservas", "r", "receptora", datos)
        assert reserva.status_code == 201, reserva.text
        assert reserva.json()["cantidadReservada"] == "30"
        assert "cantidadEntregada" not in reserva.json()
        assert reserva.json()["codigo"] == "codigo-1"
        repetida = post("/reservas", "r", "receptora", datos)
        assert repetida.status_code == 200
        assert repetida.json() == {k: v for k, v in reserva.json().items() if k != "codigo"}

        ruta = "/reservas/" + reserva.json()["reservaId"]
        rechazada = post(
            ruta + "/recogidas",
            "g",
            "donante",
            {
                "codigo": "codigo-1",
                "cantidadEntregada": 10,
                "condicionesConfirmadas": False,
            },
        )
        assert rechazada.status_code == 422, rechazada.text
        assert db.saldo == 10 and db.faltante == 0 and len(db.eventos) == 1

        recogida = post(
            ruta + "/recogidas",
            "g",
            "donante",
            {
                "codigo": "codigo-1",
                "cantidadEntregada": 10,
                "condicionesConfirmadas": True,
            },
        )
        assert recogida.status_code == 200, recogida.text
        assert recogida.json()["cantidadFaltante"] == "20"

        recepcion = post(
            ruta + "/confirmaciones",
            "c",
            "receptora",
            {
                "cantidadRecibida": 10,
                "costoTransporte": 0,
                "versionAvisoAceptada": "v1",
            },
        )
        assert recepcion.status_code == 200, recepcion.text
        assert recepcion.json()["estado"] == "cerrada"

    raiz = Path(__file__).resolve().parents[2]
    checker = run_path(str(raiz / "skills/contract-checker/scripts/check_openapi.py"))
    contrato = raiz / "docs/architecture/openapi/reservations-logistics.json"
    esperado = loads(contrato.read_text(encoding="utf-8"))
    observado = app.openapi()
    respuesta = observado["paths"]["/reservas"]["post"]["responses"]["201"]
    assert respuesta["content"]["application/json"]["schema"]["$ref"].endswith(
        "/ReservaCreadaRespuesta"
    )
    campos = observado["components"]["schemas"]["RespuestaReserva"]["properties"]
    assert campos["cantidadReservada"]["type"] == "string"
    assert "codigo" not in campos
    assert checker["compare"](esperado, observado, "/reservas") == []
    esquema = observado["components"]["schemas"]["RegistrarRecogida"]
    assert esquema["properties"]["condicionesConfirmadas"]["const"] is True
    del esquema["properties"]["condicionesConfirmadas"]["const"]
    assert checker["compare"](esperado, observado, "/reservas") == [
        "POST /reservas/{reservaId}/recogidas: cambiaron los valores permitidos "
        "de condicionesConfirmadas",
    ]


def test_recogida_en_el_instante_de_expiracion_no_consume_inventario(sistema):
    db, service = sistema
    reserva, codigo = service.crear(RECEPTORA, "r", "lote", D(30))
    db.ahora = reserva.vence
    with pytest.raises(ErrorNegocio, match="reserva_no_activa"):
        service.recoger(DONANTE, "g", reserva.id, codigo, D(10), True)
    assert db.saldo == 10 and db.faltante == 0
    assert db.reservas[reserva.id] == reserva
    assert [evento["tipo"] for evento in db.eventos] == ["ReservaCreada"]
    assert service.expirar(reserva.id).estado == "expirada"
    assert db.saldo == 40


def test_codigo_de_otra_reserva_no_modifica_ninguna(sistema):
    db, service = sistema
    primera, _ = service.crear(RECEPTORA, "r1", "lote", D(6))
    segunda, codigo_segunda = service.crear(RECEPTORA, "r2", "lote", D(6))
    with pytest.raises(ErrorNegocio, match="recogida_invalida"):
        service.recoger(DONANTE, "g", primera.id, codigo_segunda, D(6), True)
    assert db.reservas == {primera.id: primera, segunda.id: segunda}
    assert db.saldo == 28 and db.faltante == 0
    assert [evento["tipo"] for evento in db.eventos] == ["ReservaCreada", "ReservaCreada"]


def test_expiracion_por_lotes_respeta_limite_y_reintento(sistema):
    db, service = sistema
    primera, _ = service.crear(RECEPTORA, "r1", "lote", D(6))
    segunda, _ = service.crear(RECEPTORA, "r2", "lote", D(4))
    db.ahora = primera.vence

    def buscar(corte, limite):
        assert corte == db.ahora
        return [
            reserva.id
            for reserva in db.reservas.values()
            if reserva.estado == "activa" and reserva.vence <= corte
        ][:limite]

    assert [r.id for r in service.expirar_lote(buscar, 1)] == [primera.id]
    assert db.saldo == 36 and db.reservas[segunda.id].estado == "activa"
    assert [r.id for r in service.expirar_lote(buscar, 1)] == [segunda.id]
    assert service.expirar_lote(buscar, 1) == []
    assert db.saldo == 40
    assert [e["tipo"] for e in db.eventos].count("ReservaExpirada") == 2


def test_fallo_en_evento_de_recogida_permite_reintentar_sin_duplica_faltante(sistema):
    db, service = sistema
    reserva, codigo = service.crear(RECEPTORA, "r", "lote", D(30))
    argumentos = (DONANTE, "g", reserva.id, codigo, D(10), True)

    db.falla_evento = True
    with pytest.raises(RuntimeError, match="outbox"):
        service.recoger(*argumentos)

    assert db.reservas[reserva.id] == reserva
    assert db.saldo == 10 and db.faltante == 0
    assert [evento["tipo"] for evento in db.eventos] == ["ReservaCreada"]

    db.falla_evento = False
    recogida = service.recoger(*argumentos)
    assert recogida.estado == "recogida" and recogida.codigo_hash is None
    assert service.recoger(*argumentos) == recogida
    assert db.saldo == 10 and db.faltante == 20
    assert [evento["tipo"] for evento in db.eventos] == [
        "ReservaCreada",
        "RecogidaRegistrada",
    ]


def test_recogida_si_la_ventana_abre_dos_horas_despues(sistema):
    db, service = sistema
    db.espera_ventana = timedelta(hours=2)
    inicio = db.ahora + db.espera_ventana
    reserva, codigo = service.crear(RECEPTORA, "r", "lote", D(6))
    assert reserva.vence == inicio + timedelta(minutes=30)
    assert db.eventos[-1]["venceEn"] == reserva.vence

    db.ahora = inicio
    recogida = service.recoger(DONANTE, "g", reserva.id, codigo, D(6), True)
    assert recogida.estado == "recogida"
