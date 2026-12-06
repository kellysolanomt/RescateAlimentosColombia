"""Migraciones SQL por esquema. Cada contexto es dueño de las suyas.

Ubicación de los archivos (orden alfabético, p. ej. 001_reservas.sql, 002_indices.sql):

    shared  -> src/rescate/shared/migraciones_sql/
    iam     -> src/rescate/identity_access/adapters/persistence/migraciones/
    don     -> src/rescate/donations_inventory/adapters/persistence/migraciones/
    res     -> src/rescate/reservations_logistics/adapters/persistence/migraciones/
    cum     -> src/rescate/compliance_traceability/adapters/persistence/migraciones/

Las tablas se nombran con su esquema (`res.reservas`). Ninguna migración crea tablas ni
llaves foráneas en el esquema de otro contexto (ADR-002). Un archivo ya aplicado no se
edita: se agrega uno nuevo.

Ejecutar: `python -m rescate.shared.migraciones` (lo hace el contenedor al arrancar).
"""

import logging
from pathlib import Path

from sqlalchemy import Engine, text

from rescate.shared.config import configuracion
from rescate.shared.logs import configurar_logs

log = logging.getLogger(__name__)

_RAIZ = Path(__file__).resolve().parent.parent
ESQUEMAS: dict[str, Path] = {
    "shared": _RAIZ / "shared" / "migraciones_sql",
    "iam": _RAIZ / "identity_access" / "adapters" / "persistence" / "migraciones",
    "don": _RAIZ / "donations_inventory" / "adapters" / "persistence" / "migraciones",
    "res": _RAIZ / "reservations_logistics" / "adapters" / "persistence" / "migraciones",
    "cum": _RAIZ / "compliance_traceability" / "adapters" / "persistence" / "migraciones",
}
_CANDADO = 727_001  # pg_advisory_xact_lock: evita dos procesos migrando a la vez


def aplicar(motor: Engine, esquemas: dict[str, Path] | None = None) -> list[str]:
    """Aplica en orden las migraciones pendientes. Devuelve las aplicadas."""
    aplicadas: list[str] = []
    for esquema, carpeta in (esquemas or ESQUEMAS).items():
        with motor.begin() as conexion:
            conexion.execute(text("SELECT pg_advisory_xact_lock(:c)"), {"c": _CANDADO})
            conexion.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{esquema}"'))
            conexion.execute(
                text(
                    f'CREATE TABLE IF NOT EXISTS "{esquema}".migraciones_aplicadas ('
                    "nombre text PRIMARY KEY, aplicada_en timestamptz NOT NULL DEFAULT now())"
                )
            )
            hechas = set(
                conexion.execute(
                    text(f'SELECT nombre FROM "{esquema}".migraciones_aplicadas')
                ).scalars()
            )
            for archivo in sorted(carpeta.glob("*.sql")) if carpeta.is_dir() else []:
                if archivo.name in hechas:
                    continue
                conexion.exec_driver_sql(archivo.read_text(encoding="utf-8"))
                conexion.execute(
                    text(f'INSERT INTO "{esquema}".migraciones_aplicadas (nombre) VALUES (:n)'),
                    {"n": archivo.name},
                )
                aplicadas.append(f"{esquema}/{archivo.name}")
                log.info("migracion_aplicada", extra={"esquema": esquema, "archivo": archivo.name})
    return aplicadas


def main() -> None:
    from rescate.shared.bd import crear_motor

    cfg = configuracion()
    configurar_logs(cfg.nivel_log)
    motor = crear_motor(cfg)
    aplicadas = aplicar(motor)
    log.info("migraciones_terminadas", extra={"aplicadas": len(aplicadas)})
    motor.dispose()


if __name__ == "__main__":
    main()
