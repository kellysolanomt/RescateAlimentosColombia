from fastapi.testclient import TestClient

from rescate.main import create_app
from rescate.shared.dependencias import construir


def test_rf_iam_01_esc_iam_03_y_rf_iam_02_sesion(cfg, caplog):
    with TestClient(create_app(cfg)) as cliente:
        datos = {"correo": "persona@example.org", "nombre": "Persona", "contrasena": "secreto-123"}
        contrato = cliente.get("/openapi.json").json()["paths"]
        assert contrato["/iam/usuarios"]["post"]["operationId"] == "registrarUsuario"
        assert contrato["/iam/sesiones"]["post"]["operationId"] == "iniciarSesion"
        assert contrato["/iam/sesiones/actual"]["delete"]["operationId"] == "cerrarSesion"
        assert (
            cliente.post("/iam/usuarios", json={**datos, "administrador_global": True}).status_code
            == 422
        )
        alta = cliente.post("/iam/usuarios", json=datos)
        assert alta.status_code == 201
        assert set(alta.json()) == {"id", "correo", "nombre", "estado"}
        inicio = cliente.post(
            "/iam/sesiones", json={"correo": datos["correo"], "contrasena": datos["contrasena"]}
        )
        assert inicio.status_code == 201
        assert inicio.headers["cache-control"] == "no-store"
        token = inicio.json()["accessToken"]
        headers = {"Authorization": f"Bearer {token}"}
        assert cliente.delete("/iam/sesiones/actual", headers=headers).status_code == 204
        assert cliente.delete("/iam/sesiones/actual", headers=headers).status_code == 401
        assert "secreto-123" not in caplog.text
        assert token not in caplog.text


def test_modo_iam_no_hereda_fake(cfg):
    cfg.autenticacion = "iam"
    deps = construir(cfg)
    with TestClient(create_app(cfg, deps)) as cliente:
        respuesta = cliente.post(
            "/reservas",
            json={},
            headers={
                "X-Actor-Usuario": "inventado",
                "X-Actor-Organizacion": "inventada",
                "X-Actor-Perfil": "RECEPTORA",
            },
        )
        assert respuesta.status_code == 401
        assert respuesta.json()["codigo"] == "sesion_invalida"


def test_contrasena_excesiva_se_rechaza_antes_del_hash(cfg, monkeypatch):
    from rescate.identity_access.adapters.security.credenciales import SeguridadIdentidad

    def no_hash(*args):
        raise AssertionError("No debe procesar la entrada excesiva")

    monkeypatch.setattr(SeguridadIdentidad, "hash", no_hash)
    with TestClient(create_app(cfg, construir(cfg))) as cliente:
        datos = {"correo": "p@example.org", "nombre": "Persona", "contrasena": "s" * 1025}
        assert cliente.post("/iam/usuarios", json=datos).status_code == 422
        assert (
            cliente.post(
                "/iam/sesiones", json={"correo": datos["correo"], "contrasena": datos["contrasena"]}
            ).status_code
            == 422
        )
