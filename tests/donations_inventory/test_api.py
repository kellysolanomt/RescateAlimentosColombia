"""HTTP de DON con la aplicación completa (contracts/api.md)."""

import pytest
from fastapi.testclient import TestClient

from rescate.main import create_app
from rescate.shared.dependencias import construir

from .conftest import Reloj

DONANTE = {
    "X-Actor-Usuario": "usuario-espiga",
    "X-Actor-Organizacion": "org-espiga",
    "X-Actor-Perfil": "DONANTE",
}
RECEPTORA = {
    "X-Actor-Usuario": "ana",
    "X-Actor-Organizacion": "fundacion",
    "X-Actor-Perfil": "RECEPTORA",
}


def lote(**cambios) -> dict:
    return {
        "alimento": "pan tajado",
        "categoria": "CAT-01",
        "cantidad": "40",
        "unidad": "paquete",
        "pesoUnitarioKg": "0.5",
        "fechaLimite": "2026-12-09",
        "tipoFecha": "duracionMinima",
        "plazoAprovechamiento": "2026-12-08T23:00:00Z",
        "ventanaRecogida": {"inicio": "2026-12-07T13:00:00Z", "fin": "2026-12-07T22:00:00Z"},
        "conservacion": "lugar fresco y seco",
        "declaracionAptitud": True,
        **cambios,
    }


def cuerpo(*lotes, municipio="Funza") -> dict:
    return {
        "puntoRecogida": {"direccion": "Cra 10 # 5-20", "municipio": municipio},
        "lotes": list(lotes) or [lote()],
    }


@pytest.fixture
def cliente(cfg):
    deps = construir(cfg)
    deps.reloj = Reloj()
    with TestClient(create_app(cfg, deps)) as cliente:
        yield cliente


def publicar(cliente, datos=None, clave="pub-1", actor=DONANTE):
    return cliente.post(
        "/donaciones",
        headers={**actor, "Idempotency-Key": clave},
        json=cuerpo() if datos is None else datos,
    )


def test_publicar_201_y_reintento_200(cliente):
    creada = publicar(cliente)
    assert creada.status_code == 201, creada.text
    datos = creada.json()
    assert datos["publicadaEn"] == "2026-12-01T15:00:00Z"
    [resultado] = datos["lotes"]
    assert resultado["estado"] == "Publicado"
    assert resultado["motivos"] == [] and resultado["alertaVencimiento"] is False
    repetida = publicar(cliente)
    assert repetida.status_code == 200 and repetida.json() == datos


def test_publicar_con_otro_cuerpo_y_la_misma_clave_da_409(cliente):
    publicar(cliente)
    otra = publicar(cliente, cuerpo(lote(cantidad="41")))
    assert otra.status_code == 409
    assert otra.json()["codigo"] == "clave_idempotencia_reutilizada"


def test_un_lote_en_borrador_no_es_error_http(cliente):
    respuesta = publicar(cliente, cuerpo(lote(), lote(fechaLimite="2026-11-29")))
    assert respuesta.status_code == 201
    publicado, borrador = respuesta.json()["lotes"]
    assert (publicado["estado"], publicado["motivos"]) == ("Publicado", [])
    assert borrador["estado"] == "Borrador" and "fecha_limite_vencida" in borrador["motivos"]


def test_todos_en_borrador_dejan_publicada_en_nula(cliente):
    respuesta = publicar(cliente, cuerpo(lote(unidad="kilos")))
    assert respuesta.status_code == 201
    assert respuesta.json()["publicadaEn"] is None


@pytest.mark.parametrize(
    "datos",
    [
        {"puntoRecogida": {"direccion": "Cra 1", "municipio": "Funza"}, "lotes": []},
        cuerpo(municipio="Bogotá"),
        cuerpo(lote(fechaLimite="9 de diciembre")),
        cuerpo(lote(tipoFecha="consumoPreferente")),
        cuerpo(lote(cantidad="cuarenta")),
        cuerpo(lote(alimento="")),
        cuerpo(lote(plazoAprovechamiento="2026-12-08T23:00:00")),  # sin zona horaria
        {"lotes": [lote()]},
    ],
)
def test_cuerpo_fuera_de_contrato_da_422(cliente, datos):
    respuesta = publicar(cliente, datos)
    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "datos_invalidos"


def test_publicar_exige_idempotency_key(cliente):
    respuesta = cliente.post("/donaciones", headers=DONANTE, json=cuerpo())
    assert respuesta.status_code == 422


def test_sin_actor_401_y_perfil_incompatible_403(cliente):
    sin_actor = cliente.post("/donaciones", headers={"Idempotency-Key": "x"}, json=cuerpo())
    assert sin_actor.status_code == 401
    assert sin_actor.json()["codigo"] == "actor_requerido"
    receptora = publicar(cliente, actor=RECEPTORA)
    assert receptora.status_code == 403
    assert receptora.json()["codigo"] == "perfil_incompatible"
    assert cliente.get("/lotes/propios").status_code == 401
    otra = cliente.get("/lotes/propios", headers=RECEPTORA)
    assert otra.status_code == 403 and otra.json()["codigo"] == "perfil_incompatible"


def test_mis_lotes_por_http(cliente):
    publicar(cliente, cuerpo(lote(), lote(fechaLimite="2026-11-29")))
    respuesta = cliente.get("/lotes/propios", headers=DONANTE)
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert (datos["pagina"], datos["tamanoPagina"], datos["total"]) == (1, 20, 2)
    publicado = next(lote for lote in datos["lotes"] if lote["estado"] == "Publicado")
    assert publicado | {"loteId": "", "donacionId": "", "plazoAprovechamiento": ""} == {
        "loteId": "",
        "donacionId": "",
        "alimento": "pan tajado",
        "categoria": "CAT-01",
        "estado": "Publicado",
        "motivos": [],
        "unidad": "paquete",
        "cantidadTotal": "40",
        "disponible": "40",
        "comprometida": "0",
        "entregada": "0",
        "faltante": "0",
        "noAprovechada": "0",
        "fechaLimite": "2026-12-09",
        "tipoFecha": "duracionMinima",
        "plazoAprovechamiento": "",
        "vigente": True,
    }
    assert publicado["plazoAprovechamiento"] == "2026-12-08T23:00:00Z"
    borrador = next(lote for lote in datos["lotes"] if lote["estado"] == "Borrador")
    assert "fecha_limite_vencida" in borrador["motivos"] and borrador["vigente"] is False


@pytest.mark.parametrize("consulta", ["pagina=0", "tamanoPagina=51", "tamanoPagina=0"])
def test_paginacion_fuera_de_rango_da_422(cliente, consulta):
    assert cliente.get("/lotes/propios?" + consulta, headers=DONANTE).status_code == 422


ADMINISTRADOR = {
    "X-Actor-Usuario": "admin",
    "X-Actor-Organizacion": "plataforma",
    "X-Actor-Perfil": "ADMINISTRADOR",
}


@pytest.mark.parametrize("actor", [RECEPTORA, DONANTE, ADMINISTRADOR])
def test_catalogo_por_http_para_cualquier_actor(cliente, actor):
    publicar(cliente, cuerpo(lote(), lote(fechaLimite="2026-11-29")))
    respuesta = cliente.get("/lotes?municipio=Funza&categoria=CAT-01", headers=actor)
    assert respuesta.status_code == 200, respuesta.text
    datos = respuesta.json()
    assert (datos["pagina"], datos["tamanoPagina"], datos["total"]) == (1, 20, 1)
    [elegible] = datos["lotes"]
    assert elegible | {"loteId": ""} == {
        "loteId": "",
        "alimento": "pan tajado",
        "categoria": "CAT-01",
        "municipio": "Funza",
        "direccion": "Cra 10 # 5-20",
        "disponible": "40",
        "unidad": "paquete",
        "pesoUnitarioKg": "0.5",
        "fechaLimite": "2026-12-09",
        "tipoFecha": "duracionMinima",
        "plazoAprovechamiento": "2026-12-08T23:00:00Z",
        "ventanaRecogida": {"inicio": "2026-12-07T13:00:00Z", "fin": "2026-12-07T22:00:00Z"},
        "conservacion": "lugar fresco y seco",
        "donanteId": "org-espiga",
    }


def test_catalogo_filtra_por_minimo_y_pagina(cliente):
    publicar(cliente, cuerpo(lote(cantidad="8"), lote(cantidad="25"), lote(cantidad="30")))
    minimo = cliente.get("/lotes?disponibleMinimo=10", headers=RECEPTORA).json()
    assert sorted(lote["disponible"] for lote in minimo["lotes"]) == ["25", "30"]
    pagina = cliente.get("/lotes?pagina=2&tamanoPagina=2", headers=RECEPTORA).json()
    assert (pagina["total"], len(pagina["lotes"])) == (3, 1)


def test_catalogo_sin_actor_da_401(cliente):
    respuesta = cliente.get("/lotes")
    assert respuesta.status_code == 401
    assert respuesta.json()["codigo"] == "actor_requerido"


@pytest.mark.parametrize(
    "consulta",
    ["municipio=Bogotá", "disponibleMinimo=0", "disponibleMinimo=-1", "tamanoPagina=51"],
)
def test_catalogo_con_parametro_invalido_da_422(cliente, consulta):
    respuesta = cliente.get("/lotes?" + consulta, headers=RECEPTORA)
    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "datos_invalidos"


def lote_proximo(**cambios) -> dict:
    """Fecha límite a menos de 5 días de 2026-12-01 10:00 (hora de Colombia)."""
    return lote(
        fechaLimite="2026-12-04",
        tipoFecha="vencimiento",
        plazoAprovechamiento="2026-12-03T23:00:00Z",
        ventanaRecogida={"inicio": "2026-12-03T13:00:00Z", "fin": "2026-12-03T22:00:00Z"},
        **cambios,
    )


def test_publicar_con_alerta_y_bandeja_por_http(cliente):
    publicada = publicar(cliente, cuerpo(lote_proximo(), lote()))
    alertado, normal = publicada.json()["lotes"]
    assert (alertado["alertaVencimiento"], normal["alertaVencimiento"]) == (True, False)

    for actor in (DONANTE, ADMINISTRADOR):
        respuesta = cliente.get("/avisos", headers=actor)
        assert respuesta.status_code == 200, respuesta.text
        datos = respuesta.json()
        assert (datos["pagina"], datos["tamanoPagina"], datos["total"]) == (1, 20, 1)
        [aviso] = datos["avisos"]
        assert aviso | {"avisoId": ""} == {
            "avisoId": "",
            "tipo": "alertaVencimiento",
            "loteId": alertado["loteId"],
            "donanteId": "org-espiga",
            "fechaLimite": "2026-12-04",
            "tipoFecha": "vencimiento",
            "disponible": "40",
            "creadoEn": "2026-12-01T15:00:00Z",
        }


def test_bandeja_401_403_y_paginacion(cliente):
    assert cliente.get("/avisos").status_code == 401
    receptora = cliente.get("/avisos", headers=RECEPTORA)
    assert receptora.status_code == 403 and receptora.json()["codigo"] == "perfil_incompatible"
    for clave in ("a", "b", "c"):
        publicar(cliente, cuerpo(lote_proximo()), clave=clave)
    pagina = cliente.get("/avisos?pagina=2&tamanoPagina=2", headers=DONANTE).json()
    assert (pagina["total"], len(pagina["avisos"])) == (3, 1)
    assert cliente.get("/avisos?tamanoPagina=51", headers=DONANTE).status_code == 422


def test_paginacion_de_mis_lotes(cliente):
    for clave in ("a", "b", "c"):
        publicar(cliente, clave=clave)
    pagina = cliente.get("/lotes/propios?pagina=2&tamanoPagina=2", headers=DONANTE).json()
    assert (pagina["total"], len(pagina["lotes"])) == (3, 1)
