from dataclasses import replace
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from openapi_schema_validator import OAS31Validator

from rescate.main import create_app
from rescate.shared.dependencias import construir


@pytest.fixture
def cliente_org(cfg):
    deps = construir(cfg)
    with TestClient(create_app(cfg, deps)) as cliente:
        headers = {}
        ids = {}
        for nombre in ("persona", "admin"):
            correo = f"{nombre}@example.org"
            creada = cliente.post(
                "/iam/usuarios",
                json={"correo": correo, "nombre": nombre, "contrasena": "secreto-sintetico"},
            )
            ids[nombre] = creada.json()["id"]
            inicio = cliente.post(
                "/iam/sesiones", json={"correo": correo, "contrasena": "secreto-sintetico"}
            )
            headers[nombre] = {"Authorization": "Bearer " + inicio.json()["accessToken"]}
        repo = deps.extras["iam_identidad"].repositorio
        repo.usuarios[ids["admin"]] = replace(
            repo.usuarios[ids["admin"]], administrador_global=True
        )
        yield cliente, headers, ids, deps


def solicitud():
    return {
        "nombre": "Organización sintética",
        "perfil": "RECEPTORA",
        "identificacionTipo": "SINTETICA",
        "identificacionValor": "prueba-1",
        "municipio": "Funza",
        "contacto": "Contacto sintético",
    }


def test_rf_iam_01_esc_iam_40_41_representacion_por_http(cliente_org):
    cliente, headers, usuarios, _ = cliente_org
    org = cliente.post("/iam/organizaciones", headers=headers["persona"], json=solicitud()).json()
    ruta = "/iam/organizaciones/" + org["id"]
    ids = []
    for criterio in ("IDENTIDAD", "REPRESENTACION"):
        org = cliente.post(
            ruta + "/evidencias",
            headers=headers["admin"],
            json={
                "versionEsperada": org["version"],
                "criterio": criterio,
                "referencia": "sintetica",
                "tipo": "sintetico",
                "emisor": "sintetico",
                "fechaEmision": "2026-12-01",
                "resultado": "Aceptada",
                "usuarioRepresentadoId": usuarios["persona"]
                if criterio == "REPRESENTACION"
                else None,
            },
        ).json()
        ids.append(org["evidencias"][-1]["id"])
    datos = {
        "versionEsperada": org["version"],
        "usuarioId": usuarios["persona"],
        "motivo": "Revisión",
        "evidenciaIds": ids,
    }
    assert (
        cliente.post(ruta + "/representantes", headers=headers["persona"], json=datos).status_code
        == 403
    )
    assert (
        cliente.post(
            ruta + "/representantes",
            headers=headers["admin"],
            json=datos | {"rol": "ADMINISTRADOR"},
        ).status_code
        == 422
    )
    respuesta = cliente.post(ruta + "/representantes", headers=headers["admin"], json=datos)
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "Pendiente"
    assert cliente.get(ruta, headers=headers["persona"]).status_code == 200
    assert (
        cliente.post(ruta + "/representantes", headers=headers["admin"], json=datos).status_code
        == 409
    )


def test_rf_iam_01_03_solicitud_aislada_y_sin_rol_desde_cliente(cliente_org):
    cliente, headers, _, _ = cliente_org
    assert cliente.post("/iam/organizaciones", json=solicitud()).status_code == 401
    assert (
        cliente.post(
            "/iam/organizaciones",
            headers=headers["persona"],
            json=solicitud() | {"estado": "Verificada"},
        ).status_code
        == 422
    )
    creada = cliente.post("/iam/organizaciones", headers=headers["persona"], json=solicitud())
    assert creada.status_code == 201 and creada.json()["estado"] == "Pendiente"
    ruta = "/iam/organizaciones/" + creada.json()["id"]
    assert cliente.get(ruta, headers=headers["persona"]).status_code == 404
    assert cliente.get(ruta, headers=headers["admin"]).status_code == 200
    assert (
        cliente.post(
            "/iam/organizaciones", headers=headers["persona"], json=solicitud()
        ).status_code
        == 409
    )


def test_rf_iam_04_05_api_aprobar_y_suspender(cliente_org):
    cliente, headers, ids, deps = cliente_org
    org = cliente.post("/iam/organizaciones", headers=headers["persona"], json=solicitud()).json()
    ruta = "/iam/organizaciones/" + org["id"]
    evidencia_ids = []
    for criterio in ("ESAL", "OBJETO_SOCIAL", "LOGISTICA"):
        respuesta = cliente.post(
            ruta + "/evidencias",
            headers=headers["admin"],
            json={
                "versionEsperada": org["version"],
                "criterio": criterio,
                "referencia": "ref-sintetica",
                "tipo": "Sintético",
                "emisor": "Emisor sintético",
                "fechaEmision": "2026-12-01",
                "resultado": "Aceptada",
            },
        )
        assert respuesta.status_code == 201, respuesta.text
        org = respuesta.json()
        assert org["evidencias"][-1]["revisadaPor"] == ids["admin"]
        evidencia_ids.append(org["evidencias"][-1]["id"])
    decision = {
        "versionEsperada": org["version"],
        "aprobar": True,
        "motivo": "Revisión sintética",
        "evidenciaIds": evidencia_ids,
    }
    assert (
        cliente.post(ruta + "/decisiones", headers=headers["persona"], json=decision).status_code
        == 403
    )
    assert (
        cliente.post(
            ruta + "/decisiones", headers=headers["admin"], json=decision | {"aprobar": "false"}
        ).status_code
        == 422
    )
    aprobada = cliente.post(ruta + "/decisiones", headers=headers["admin"], json=decision)
    assert aprobada.status_code == 201, aprobada.text
    assert aprobada.json()["organizacion"]["estado"] == "Verificada"
    contrato = yaml.safe_load(
        Path("specs/001-identity-access/contracts/organizaciones.openapi.yaml").read_text(
            encoding="utf-8"
        )
    )
    OAS31Validator(
        {"$ref": "#/components/schemas/Organizacion", "components": contrato["components"]}
    ).validate(aprobada.json()["organizacion"])
    esquema_http = cliente.get("/openapi.json").json()
    assert esquema_http["paths"]["/iam/organizaciones"]["post"]["responses"]["422"]["content"][
        "application/json"
    ]["schema"]["$ref"].endswith("/ErrorRespuesta")
    assert (
        cliente.post(ruta + "/decisiones", headers=headers["admin"], json=decision).status_code
        == 409
    )
    suspendida = cliente.post(
        ruta + "/suspensiones",
        headers=headers["admin"],
        json={
            "versionEsperada": aprobada.json()["organizacion"]["version"],
            "motivo": "Revisión pendiente",
        },
    )
    assert (
        suspendida.status_code == 201
        and suspendida.json()["organizacion"]["estado"] == "Suspendida"
    )
    assert len(deps.extras["iam_organizaciones"].repositorio.decisiones) == 2
