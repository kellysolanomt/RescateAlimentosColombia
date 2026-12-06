import types

from fastapi import FastAPI
from fastapi.testclient import TestClient

from rescate import main
from rescate.shared.dependencias import construir


def test_salud_y_preparacion_sin_bd(cfg):
    cliente = TestClient(main.create_app(cfg))
    assert cliente.get("/salud").json() == {"estado": "ok"}
    assert cliente.get("/salud/lista").json() == {"estado": "lista", "bd": "memoria"}


def test_toda_respuesta_lleva_request_id(cfg):
    cliente = TestClient(main.create_app(cfg))
    assert cliente.get("/salud").headers["X-Request-ID"]


def test_contextos_se_componen_sin_editar_main(cfg, monkeypatch):
    llamadas = []
    composicion = types.SimpleNamespace(
        proveer=lambda deps: llamadas.append("proveer"),
        registrar=lambda app, deps: (
            llamadas.append("registrar"),
            app.add_api_route("/demo", lambda: {"ok": True}),
        ),
    )
    monkeypatch.setattr(main, "_composiciones", lambda: [composicion])
    app = main.create_app(cfg)
    assert isinstance(app, FastAPI)
    assert llamadas == ["proveer", "registrar"]
    assert TestClient(app).get("/demo").json() == {"ok": True}


def test_proveer_reemplaza_un_puerto_para_todos_los_contextos(cfg, monkeypatch):
    real = object()
    vistos = []
    proveedor = types.SimpleNamespace(proveer=lambda deps: setattr(deps, "inventario", real))
    consumidor = types.SimpleNamespace(registrar=lambda app, deps: vistos.append(deps.inventario))
    monkeypatch.setattr(main, "_composiciones", lambda: [consumidor, proveedor])
    main.create_app(cfg)
    assert vistos == [real]


def test_lote_demo_solo_en_entorno_local(cfg):
    assert construir(cfg).inventario.lotes == {}
    local = cfg.model_copy(update={"entorno": "local"})
    assert "lote-demo-1" in construir(local).inventario.lotes
