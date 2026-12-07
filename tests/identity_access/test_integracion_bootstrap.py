from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text

from rescate.identity_access.adapters.persistence.inicializacion import InicializacionSql
from rescate.identity_access.application.inicializacion import ServicioInicializacion
from rescate.shared.errores import Conflicto, NoEncontrado
from rescate.shared.migraciones import aplicar
from rescate.shared.uow import UnidadDeTrabajoSql

pytestmark = pytest.mark.integracion


@pytest.fixture
def inicializacion_sql(url_bd):
    # Esquema aislado mediante BD temporal: el bootstrap es único para toda una BD.
    administrador = create_engine(url_bd, isolation_level="AUTOCOMMIT")
    nombre = "iam_bootstrap_" + uuid4().hex
    with administrador.connect() as c:
        c.exec_driver_sql('CREATE DATABASE "' + nombre + '"')
    motor = create_engine(administrador.url.set(database=nombre))
    aplicar(motor, {"iam": Path("src/rescate/identity_access/adapters/persistence/migraciones")})
    ids = [str(uuid4()), str(uuid4())]
    with motor.begin() as c:
        for id in ids:
            c.execute(
                text(
                    "INSERT INTO iam.usuarios (id,correo_normalizado,nombre,hash_credencial) "
                    "VALUES (:id,:correo,'Sintética','hash-sintetico')"
                ),
                {"id": id, "correo": id + "@example.org"},
            )
    servicio = ServicioInicializacion(
        lambda: UnidadDeTrabajoSql(motor), InicializacionSql(), lambda: datetime.now(UTC)
    )
    try:
        yield servicio, motor, ids
    finally:
        motor.dispose()
        with administrador.connect() as c:
            c.exec_driver_sql('DROP DATABASE "' + nombre + '" WITH (FORCE)')
        administrador.dispose()


def test_rf_iam_01_03_bootstrap_una_vez_sin_membresia(inicializacion_sql):
    servicio, motor, ids = inicializacion_sql
    id = servicio.inicializar("  " + ids[0].upper() + "@EXAMPLE.ORG ")
    assert id == ids[0]
    with pytest.raises(Conflicto, match="administracion_ya_inicializada"):
        servicio.inicializar(ids[1] + "@example.org")
    with motor.begin() as c:
        assert (
            c.execute(
                text("SELECT count(*) FROM iam.usuarios WHERE administrador_global")
            ).scalar_one()
            == 1
        )
        assert c.execute(text("SELECT count(*) FROM iam.membresias")).scalar_one() == 0
        c.execute(text("UPDATE iam.usuarios SET administrador_global=false"))
    with pytest.raises(Conflicto, match="administracion_ya_inicializada"):
        servicio.inicializar(ids[1] + "@example.org")


def test_bootstrap_candidatos_concurrentes(inicializacion_sql):
    servicio, motor, ids = inicializacion_sql

    def iniciar(id):
        try:
            servicio.inicializar(id + "@example.org")
            return "creado"
        except Conflicto:
            return "rechazado"

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(iniciar, ids)) == ["creado", "rechazado"]
    with motor.connect() as c:
        assert c.execute(text("SELECT count(*) FROM iam.administracion_inicial")).scalar_one() == 1


@pytest.mark.parametrize("inactivo", [False, True])
def test_bootstrap_usuario_ausente_o_inactivo_no_consume_inicializacion(
    inicializacion_sql, inactivo
):
    servicio, motor, ids = inicializacion_sql
    correo = "ausente@example.org"
    if inactivo:
        with motor.begin() as c:
            c.execute(
                text("UPDATE iam.usuarios SET estado='Deshabilitado' WHERE id=:id"), {"id": ids[0]}
            )
        correo = ids[0] + "@example.org"
    with pytest.raises(NoEncontrado):
        servicio.inicializar(correo)
    assert servicio.inicializar(ids[1] + "@example.org") == ids[1]


def test_bootstrap_administrador_existente_inactivo_no_reabre(inicializacion_sql):
    servicio, motor, ids = inicializacion_sql
    with motor.begin() as c:
        c.execute(
            text(
                "UPDATE iam.usuarios SET administrador_global=true,estado='Deshabilitado' "
                "WHERE id=:id"
            ),
            {"id": ids[0]},
        )
    with pytest.raises(Conflicto):
        servicio.inicializar(ids[1] + "@example.org")


def test_bootstrap_rollback_y_reintento(inicializacion_sql):
    servicio, motor, ids = inicializacion_sql

    class FalloAlCerrar(UnidadDeTrabajoSql):
        def __exit__(self, *args):
            error = RuntimeError("fallo-inyectado")
            super().__exit__(RuntimeError, error, None)
            raise error

    con_fallo = ServicioInicializacion(
        lambda: FalloAlCerrar(motor), InicializacionSql(), servicio.reloj
    )
    with pytest.raises(RuntimeError, match="fallo-inyectado"):
        con_fallo.inicializar(ids[0] + "@example.org")
    with motor.connect() as c:
        assert c.execute(text("SELECT count(*) FROM iam.administracion_inicial")).scalar_one() == 0
        assert (
            c.execute(
                text("SELECT count(*) FROM iam.usuarios WHERE administrador_global")
            ).scalar_one()
            == 0
        )
    assert servicio.inicializar(ids[1] + "@example.org") == ids[1]
