"""Las fixtures `publicar_lote` y `lote_del_donante` de tests/conftest.py, que usan RES y CUM
para preparar lotes con el inventario real de DON (T024)."""

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from rescate.main import create_app
from rescate.shared.dependencias import construir

from .conftest import Reloj

RECEPTORA = {
    "X-Actor-Usuario": "ana",
    "X-Actor-Organizacion": "fundacion",
    "X-Actor-Perfil": "RECEPTORA",
}


@pytest.fixture
def app(cfg):
    deps = construir(cfg)
    with TestClient(create_app(cfg, deps)) as cliente:
        yield cliente, deps


def test_publica_un_lote_que_se_reserva_y_se_recoge_enseguida(app, publicar_lote, lote_del_donante):
    cliente, _ = app
    lote_id, donacion_id = publicar_lote(cliente, "40")
    assert lote_id and donacion_id

    creada = cliente.post(
        "/reservas",
        headers={**RECEPTORA, "Idempotency-Key": "k-1"},
        json={"loteId": lote_id, "cantidad": "30"},
    )
    assert creada.status_code == 201, creada.text
    reserva = creada.json()
    lote = lote_del_donante(cliente, lote_id)
    assert (Decimal(lote["disponible"]), Decimal(lote["comprometida"])) == (10, 30)

    recogida = cliente.post(
        f"/reservas/{reserva['reservaId']}/recogidas",
        headers={
            "X-Actor-Usuario": "u-panaderia",
            "X-Actor-Organizacion": "panaderia",
            "X-Actor-Perfil": "DONANTE",
            "Idempotency-Key": "k-2",
        },
        json={
            "codigo": reserva["codigo"],
            "cantidadEntregada": "10",
            "condicionesConfirmadas": True,
        },
    )
    assert recogida.status_code == 200, recogida.text  # la ventana ya está abierta
    lote = lote_del_donante(cliente, lote_id)
    assert (Decimal(lote["entregada"]), Decimal(lote["faltante"])) == (10, 20)


def test_acepta_otro_donante_y_campos_del_lote(app, publicar_lote, lote_del_donante):
    cliente, _ = app
    lote_id, _ = publicar_lote(cliente, "12.5", donante="mercado", unidad="kg")

    lote = lote_del_donante(cliente, lote_id, donante="mercado")
    assert (lote["cantidadTotal"], lote["unidad"]) == ("12.5", "kg")
    with pytest.raises(AssertionError):
        lote_del_donante(cliente, lote_id)  # otra organización no lo ve


def test_cabeceras_explicitas_reemplazan_al_donante_fake(app, publicar_lote, lote_del_donante):
    """Como en el modo `iam`, quien prueba identifica al donante con sus propias cabeceras."""
    cliente, _ = app
    propias = {
        "X-Actor-Usuario": "u-verdulera",
        "X-Actor-Organizacion": "verdulera",
        "X-Actor-Perfil": "DONANTE",
    }
    lote_id, _ = publicar_lote(cliente, "5", donante="ignorado", cabeceras=propias)

    assert lote_del_donante(cliente, lote_id, cabeceras=propias)["donacionId"]
    with pytest.raises(AssertionError):
        lote_del_donante(cliente, lote_id, donante="ignorado")


def test_usa_la_hora_de_la_app_si_la_prueba_la_fija(cfg, publicar_lote, lote_del_donante):
    deps = construir(cfg)
    deps.reloj = Reloj()  # 2026-12-01 10:00 en Colombia
    with TestClient(create_app(cfg, deps)) as cliente:
        lote_id, _ = publicar_lote(cliente, ahora=deps.reloj())
        assert lote_del_donante(cliente, lote_id)["fechaLimite"] == "2026-12-11"


def test_falla_claro_si_el_lote_no_queda_publicado(app, publicar_lote):
    cliente, _ = app
    with pytest.raises(AssertionError, match="categoria_no_admitida"):
        publicar_lote(cliente, categoria="CAT-99")
