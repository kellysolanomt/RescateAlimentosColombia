from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text

from rescate.identity_access.adapters.persistence.identidad import RepositorioIdentidadSql
from rescate.identity_access.adapters.security.credenciales import SeguridadIdentidad
from rescate.identity_access.application.identidad import ServicioIdentidad
from rescate.shared.errores import Conflicto, NoAutenticado
from rescate.shared.migraciones import aplicar
from rescate.shared.uow import UnidadDeTrabajoSql

pytestmark = pytest.mark.integracion


@pytest.fixture
def acceso_sql(url_bd):
    motor = create_engine(url_bd)
    carpeta = Path("src/rescate/identity_access/adapters/persistence/migraciones")
    aplicar(motor, {"iam": carpeta})
    repo = RepositorioIdentidadSql()
    seguridad = SeguridadIdentidad("clave-sintetica-solo-para-pruebas-sql-123456789")
    fabrica = lambda: UnidadDeTrabajoSql(motor)  # noqa: E731
    servicio = ServicioIdentidad(fabrica, repo, seguridad, lambda: datetime.now(UTC))
    correo = f"iam-{uuid4()}@example.org"
    yield servicio, repo, fabrica, correo
    with motor.begin() as conexion:
        conexion.execute(
            text(
                "DELETE FROM iam.sesiones WHERE usuario_id IN "
                "(SELECT id FROM iam.usuarios WHERE correo_normalizado = :correo)"
            ),
            {"correo": correo},
        )
        conexion.execute(
            text("DELETE FROM iam.usuarios WHERE correo_normalizado = :correo"), {"correo": correo}
        )
    motor.dispose()


def test_rf_iam_02_esc_iam_08_revocacion_persistida(acceso_sql):
    servicio, repo, fabrica, correo = acceso_sql
    usuario = servicio.registrar(correo, "Persona", "secreto-sql")
    token, sesion = servicio.iniciar(correo, "secreto-sql")
    with fabrica() as uow:
        assert repo.por_id(uow, usuario.id).hash_credencial.startswith("$argon2id$")
        assert repo.sesion(uow, sesion.id).usuario_id == usuario.id
    servicio.cerrar(token)
    # Nueva instancia: no se confía en una revocación guardada solo en memoria.
    otro = ServicioIdentidad(fabrica, RepositorioIdentidadSql(), servicio.seguridad, servicio.reloj)
    with pytest.raises(NoAutenticado):
        otro.autenticar(token)


def test_rf_iam_01_esc_iam_02_unicidad_real(acceso_sql):
    servicio, _, _, correo = acceso_sql

    def crear(_):
        try:
            servicio.registrar(correo, "Persona", "secreto-sql")
            return "creada"
        except Conflicto:
            return "duplicada"

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(crear, range(2))) == ["creada", "duplicada"]


def test_sesion_se_revierte_si_falla_uow(acceso_sql):
    servicio, repo, fabrica, correo = acceso_sql
    servicio.registrar(correo, "Persona", "secreto-sql")
    _, sesion = servicio.iniciar(correo, "secreto-sql")
    from dataclasses import replace

    with pytest.raises(RuntimeError, match="fallo-inyectado"):
        with fabrica() as uow:
            repo.guardar_sesion(uow, replace(sesion, revocada_en=datetime.now(UTC)))
            raise RuntimeError("fallo-inyectado")
    with fabrica() as uow:
        assert repo.sesion(uow, sesion.id).revocada_en is None
