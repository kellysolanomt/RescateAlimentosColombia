"""Integración IAM → DON → RES → CUM con BD aislada y sesión real.

Los expedientes verificados se preparan como fixture, no se acredita aquí el
aprovisionamiento administrativo por HTTP ni la carrera de suspensión concurrente.
"""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from rescate.identity_access.domain.organizaciones import (
    DatosOrganizacion,
    Organizacion,
    PerfilOrganizacion,
)
from rescate.main import create_app
from rescate.shared.dependencias import construir
from rescate.shared.migraciones import aplicar

pytestmark = pytest.mark.integracion


def test_suspension_antes_y_despues_recogida_persistida(
    cfg, url_bd, publicar_lote, lote_del_donante
):
    """RF-IAM-03/05: cierre permitido, nuevas reservas/recogida bloqueadas."""
    nombre = "iam_recorrido_" + uuid4().hex
    gestor = create_engine(url_bd, isolation_level="AUTOCOMMIT")
    motor = None
    try:
        with gestor.connect() as conexion:
            conexion.execute(text(f'CREATE DATABASE "{nombre}"'))
        url = make_url(url_bd).set(database=nombre)
        motor = create_engine(url)
        aplicar(motor)
        cfg.autenticacion = "iam"
        cfg.database_url = url.render_as_string(hide_password=False)
        deps = construir(cfg, motor)
        deps.reloj = lambda: datetime.now(UTC)
        with TestClient(create_app(cfg, deps)) as cliente:
            identidad = deps.extras["iam_identidad"]
            servicio = deps.extras["iam_organizaciones"]
            persona = identidad.registrar("miembro@example.org", "Fixture", "sintetica")
            admin = identidad.registrar("admin@example.org", "Fixture admin", "sintetica")
            # Aprovisionamiento sintético solo en esquema IAM; no es una ruta pública.
            with motor.begin() as conexion:
                conexion.execute(
                    text("UPDATE iam.usuarios SET administrador_global=true WHERE id=:id"),
                    {"id": admin.id},
                )
            organizaciones = {}
            for perfil in PerfilOrganizacion:
                org = Organizacion(
                    str(uuid4()),
                    "Fixture verificada",
                    perfil,
                    "Verificada",
                    datos=DatosOrganizacion("SINTETICA", str(uuid4()), "Funza", "Fixture"),
                )
                with deps.unidad_de_trabajo() as uow:
                    servicio.repositorio.crear(uow, org)
                with motor.begin() as conexion:
                    conexion.execute(
                        text(
                            "INSERT INTO iam.membresias "
                            "(usuario_id,organizacion_id,rol,activa) VALUES (:u,:o,:r,true)"
                        ),
                        {"u": persona.id, "o": org.id, "r": perfil.value},
                    )
                organizaciones[perfil.value] = org
            token, _ = identidad.iniciar(persona.correo, "sintetica")
            token_admin, _ = identidad.iniciar(admin.correo, "sintetica")

            def headers(org=None, administrador=False):
                resultado = {
                    "Authorization": "Bearer " + (token_admin if administrador else token),
                    "Idempotency-Key": str(uuid4()),
                }
                if org:
                    resultado["X-Organizacion-Id"] = org.id
                return resultado

            donante = organizaciones["DONANTE"]
            receptora = organizaciones["RECEPTORA"]
            lote_id, _ = publicar_lote(cliente, "10", cabeceras=headers(donante))
            reservas = []
            for _ in range(2):
                respuesta = cliente.post(
                    "/reservas",
                    headers=headers(receptora),
                    json={"loteId": lote_id, "cantidad": "2"},
                )
                assert respuesta.status_code == 201, respuesta.text
                reservas.append(respuesta.json())

            def recoger(reserva):
                return cliente.post(
                    f"/reservas/{reserva['reservaId']}/recogidas",
                    headers=headers(donante),
                    json={
                        "codigo": reserva["codigo"],
                        "cantidadEntregada": "2",
                        "condicionesConfirmadas": True,
                    },
                )

            assert recoger(reservas[0]).status_code == 200
            suspendida = cliente.post(
                f"/iam/organizaciones/{receptora.id}/suspensiones",
                headers=headers(administrador=True),
                json={"versionEsperada": 1, "motivo": "Fixture suspensión"},
            )
            assert suspendida.status_code == 201, suspendida.text
            denegada = recoger(reservas[1])
            assert denegada.status_code == 403, denegada.text
            assert denegada.json()["codigo"] == "organizacion_no_verificada"
            nueva = cliente.post(
                "/reservas",
                headers=headers(receptora),
                json={"loteId": lote_id, "cantidad": "1"},
            )
            assert nueva.status_code == 403, nueva.text
            recibida = cliente.post(
                f"/reservas/{reservas[0]['reservaId']}/confirmaciones",
                headers=headers(receptora),
                json={
                    "cantidadRecibida": "2",
                    "costoTransporte": "0",
                    "versionAvisoAceptada": "v1",
                },
            )
            assert recibida.status_code == 200, recibida.text
            assert recibida.json()["estado"] == "cerrada"
            saldo = lote_del_donante(cliente, lote_id, cabeceras=headers(donante))
            assert (saldo["disponible"], saldo["comprometida"], saldo["entregada"]) == (
                "6",
                "2",
                "2",
            )
            deps.publicador.publicar_pendientes()
            expediente = cliente.get(
                f"/auditoria/expedientes/{lote_id}", headers=headers(administrador=True)
            )
            assert expediente.status_code == 200, expediente.text
            registros = expediente.json()["registros"]
            assert any(r["tipo"] == "RecogidaRegistrada" for r in registros)
            assert any(r["tipo"] == "RecepcionConfirmada" for r in registros)
            assert expediente.json()["integridad"]["integra"] is True
    finally:
        if motor is not None:
            motor.dispose()
        with gestor.connect() as conexion:
            conexion.execute(text(f'DROP DATABASE IF EXISTS "{nombre}" WITH (FORCE)'))
        gestor.dispose()
