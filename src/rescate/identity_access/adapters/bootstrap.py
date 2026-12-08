"""Comando local de una sola ejecución sobre cuenta activa ya registrada.

DATABASE_URL debe proceder del entorno; nunca se acepta contraseña en argumentos.
Las migraciones se aplican mediante el arranque habitual, no desde este comando.
"""

import argparse
import os
import sys
from datetime import UTC, datetime

from sqlalchemy import create_engine

from rescate.identity_access.adapters.persistence.inicializacion import InicializacionSql
from rescate.identity_access.application.inicializacion import ServicioInicializacion
from rescate.shared.errores import ErrorNegocio
from rescate.shared.uow import UnidadDeTrabajoSql


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Habilitar una sola vez el administrador inicial")
    parser.add_argument("--correo", required=True, help="Cuenta activa registrada previamente")
    args = parser.parse_args(argv)
    url = os.environ.get("DATABASE_URL")
    if not url:
        print("database_url_requerida", file=sys.stderr)
        return 2
    motor = None
    try:
        motor = create_engine(
            url,
            connect_args={"connect_timeout": 2, "options": "-c statement_timeout=5000"},
        )
        servicio = ServicioInicializacion(
            lambda: UnidadDeTrabajoSql(motor), InicializacionSql(), lambda: datetime.now(UTC)
        )
        servicio.inicializar(args.correo)
        print("administracion_inicializada")
        return 0
    except ErrorNegocio as error:
        print(error.codigo, file=sys.stderr)
        return 2
    except Exception:
        # La consola no debe filtrar URL, credenciales ni trazas del controlador.
        print("inicializacion_no_disponible", file=sys.stderr)
        return 3
    finally:
        if motor is not None:
            motor.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
