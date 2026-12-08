"""Casos de uso de auditoría con la unidad de trabajo en memoria (US1, US2)."""

import threading
from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from rescate.compliance_traceability.adapters.persistence.auditoria import (
    RepositorioAuditoriaEnMemoria,
)
from rescate.compliance_traceability.application.auditoria import ServicioAuditoria
from rescate.compliance_traceability.domain.auditoria import (
    CONSULTA_DENEGADA,
    HUELLA_GENESIS,
    verificar_cadena,
)
from rescate.shared.contratos.autorizacion import Actor, Perfil
from rescate.shared.errores import NoAutorizado, NoEncontrado
from rescate.shared.eventos import EventoDominio
from rescate.shared.fakes import AutorizacionFake
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria

AHORA = datetime(2026, 12, 6, 20, 0, tzinfo=UTC)
ADMIN = Actor("u-admin", "plataforma", Perfil.ADMINISTRADOR)
FUNDACION = Actor("u-fun", "fundacion", Perfil.RECEPTORA)
AJENA = Actor("u-otra", "otra-fundacion", Perfil.RECEPTORA)


@pytest.fixture
def sistema():
    almacen = AlmacenEnMemoria()
    repo = RepositorioAuditoriaEnMemoria()
    servicio = ServicioAuditoria(
        lambda: UnidadDeTrabajoEnMemoria(almacen), repo, AutorizacionFake(), lambda: AHORA
    )
    return servicio, repo


def reserva_creada(reserva="reserva-1", lote="lote-1", receptora="fundacion") -> EventoDominio:
    return EventoDominio(
        "ReservaCreada",
        "RES",
        reserva,
        {
            "reservaId": reserva,
            "loteId": lote,
            "donanteId": "panaderia",
            "receptoraId": receptora,
            "cantidadReservada": Decimal("6"),
            "unidad": "pan",
            "venceEn": AHORA,
        },
        actor_id="u-fun",
        ocurrido_en=AHORA,
    )


def inventario_comprometido(lote="lote-1", reserva="reserva-1") -> EventoDominio:
    return EventoDominio(
        "InventarioComprometido",
        "DON",
        lote,
        {
            "loteId": lote,
            "asignacionId": "asig-1",
            "reservaId": reserva,
            "cantidad": Decimal("6"),
            "unidad": "pan",
            "disponibleRestante": Decimal("34"),
        },
    )


# --- US1: asentar ---------------------------------------------------------------------


def test_esc_cum_01_se_audita_la_creacion_de_una_reserva(sistema):
    """@RF-CUM-01 @ESC-CUM-01: registro con actor, fecha, entidad, cambio y huella encadenada."""
    servicio, repo = sistema
    registro = servicio.asentar_evento(reserva_creada())
    assert registro is not None and registro.secuencia == 1
    assert (registro.tipo, registro.contexto, registro.agregado_id) == (
        "ReservaCreada",
        "RES",
        "reserva-1",
    )
    assert registro.actor_id == "u-fun"
    assert registro.datos["cantidadReservada"] == "6"
    assert registro.huella_anterior == HUELLA_GENESIS
    segundo = servicio.asentar_evento(inventario_comprometido())
    assert segundo.huella_anterior == registro.huella
    assert verificar_cadena(repo.registros).integra


def test_esc_cum_02_un_evento_recibido_dos_veces_no_duplica_la_auditoria(sistema):
    """@RF-CUM-01 @ESC-CUM-02: el mismo idEvento produce un solo registro (RN-07, I-AUD-2)."""
    servicio, repo = sistema
    evento = reserva_creada()
    assert servicio.asentar_evento(evento) is not None
    assert servicio.asentar_evento(evento) is None
    assert len(repo.registros) == 1


def test_los_eventos_no_auditables_se_ignoran_sin_error(sistema):
    servicio, repo = sistema
    propio = EventoDominio(
        "PrevalidacionCompletada",
        "CUM",
        "p-1",
        {"prevalidacionId": "p-1", "loteId": None, "resultado": {}, "modo": "Reglas"},
    )
    assert servicio.asentar_evento(propio) is None
    assert repo.registros == []


def test_asientos_concurrentes_no_bifurcan_la_cadena(sistema):
    servicio, repo = sistema
    eventos = [reserva_creada(reserva=f"r-{i}") for i in range(40)]
    hilos = [threading.Thread(target=servicio.asentar_evento, args=(e,)) for e in eventos]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    assert len(repo.registros) == 40
    assert len({r.huella_anterior for r in repo.registros}) == 40
    assert verificar_cadena(repo.registros).integra


def test_si_la_transaccion_falla_el_registro_se_revierte(sistema, monkeypatch):
    servicio, repo = sistema

    def falla(*_):
        raise RuntimeError("caída simulada después de agregar")

    original = repo.agregar

    def agregar_y_fallar(uow, registro):
        original(uow, registro)
        falla()

    monkeypatch.setattr(repo, "agregar", agregar_y_fallar)
    with pytest.raises(RuntimeError):
        servicio.asentar_evento(reserva_creada())
    assert repo.registros == []  # el outbox del emisor reintentará


# --- US2: expediente ------------------------------------------------------------------


def test_el_expediente_de_un_lote_incluye_sus_reservas_en_orden(sistema):
    servicio, _ = sistema
    servicio.asentar_evento(inventario_comprometido())
    servicio.asentar_evento(reserva_creada())
    servicio.asentar_evento(reserva_creada(reserva="r-otro-lote", lote="lote-2"))
    expediente = servicio.consultar_expediente(ADMIN, "lote-1")
    assert [r.tipo for r in expediente.registros] == ["InventarioComprometido", "ReservaCreada"]
    assert expediente.integridad.integra and expediente.integridad.verificados == 3


def test_esc_cum_03_receptora_ajena_no_puede_consultar_y_queda_auditado(sistema):
    """@RF-CUM-02 @ESC-CUM-03: acceso negado a una entrega ajena; el intento queda en auditoría."""
    servicio, repo = sistema
    servicio.asentar_evento(reserva_creada())
    with pytest.raises(NoAutorizado) as error:
        servicio.consultar_expediente(AJENA, "reserva-1")
    assert error.value.codigo == "no_participante"
    denegada = repo.registros[-1]
    assert denegada.tipo == CONSULTA_DENEGADA
    assert denegada.datos["organizacionId"] == "otra-fundacion"
    assert verificar_cadena(repo.registros).integra
    # el administrador ve el intento en el expediente del identificador
    tipos = [r.tipo for r in servicio.consultar_expediente(ADMIN, "reserva-1").registros]
    assert tipos == ["ReservaCreada", CONSULTA_DENEGADA]


def test_un_participante_ve_solo_los_registros_en_que_participa(sistema):
    servicio, _ = sistema
    servicio.asentar_evento(inventario_comprometido())  # sin organizaciones
    servicio.asentar_evento(reserva_creada())
    expediente = servicio.consultar_expediente(FUNDACION, "lote-1")
    assert [r.tipo for r in expediente.registros] == ["ReservaCreada"]


def test_identificador_inexistente_404_para_admin_y_403_para_los_demas(sistema):
    servicio, _ = sistema
    with pytest.raises(NoEncontrado):
        servicio.consultar_expediente(ADMIN, "no-existe")
    with pytest.raises(NoAutorizado):
        servicio.consultar_expediente(FUNDACION, "no-existe")


def test_esc_cum_04_la_consulta_detecta_un_registro_alterado(sistema):
    """@RF-CUM-02 @ESC-CUM-04: un registro alterado fuera de la aplicación rompe la cadena."""
    servicio, repo = sistema
    for i in range(3):
        servicio.asentar_evento(reserva_creada(reserva=f"r-{i}"))
    repo.registros[1] = replace(
        repo.registros[1], datos={**repo.registros[1].datos, "cantidadReservada": "999"}
    )
    integridad = servicio.consultar_expediente(ADMIN, "lote-1").integridad
    assert (integridad.integra, integridad.primer_registro_roto) == (False, 2)
