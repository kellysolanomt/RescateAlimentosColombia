"""Conexión a PostgreSQL con tiempos acotados, para responder 503 rápido si la base cae
(NFR-RES-02, NFR-DON-02, NFR-IAM-02: 503 en ≤ 2 s)."""

import logging
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as TiempoAgotado

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from rescate.shared.config import Configuracion

log = logging.getLogger(__name__)


def crear_motor(cfg: Configuracion) -> Engine:
    if not cfg.database_url:
        raise ValueError("DATABASE_URL no está configurada")
    return create_engine(
        cfg.database_url,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=10,
        pool_timeout=cfg.bd_timeout_conexion_s,
        connect_args={
            # Conectar: libpq trata valores menores de 2 s como 2 s.
            "connect_timeout": max(2, int(cfg.bd_timeout_conexion_s)),
            # Conexión ya abierta con un servidor colgado: sin esto, el ping del pool y las
            # consultas esperan indefinidamente (statement_timeout corre en el servidor).
            "tcp_user_timeout": int(cfg.bd_timeout_conexion_s * 1000),
            "keepalives": 1,
            "keepalives_idle": 5,
            "keepalives_interval": 1,
            "keepalives_count": 2,
            "options": f"-c statement_timeout={cfg.bd_timeout_sentencia_ms}",
        },
    )


_sondas = ThreadPoolExecutor(max_workers=2, thread_name_prefix="sonda-bd")


def _consultar(motor: Engine) -> None:
    with motor.connect() as conexion:
        conexion.execute(text("SELECT 1"))


def bd_disponible(motor: Engine, limite_s: float = 1.5) -> bool:
    """Sonda con tiempo límite propio: un servidor colgado que sigue aceptando TCP no
    dispara los timeouts de libpq, y la sonda no debe esperar indefinidamente."""
    try:
        _sondas.submit(_consultar, motor).result(timeout=limite_s)
        return True
    except TiempoAgotado:
        log.warning("bd_no_disponible", extra={"causa": "tiempo_agotado"})
        return False
    except SQLAlchemyError:
        log.warning("bd_no_disponible", extra={"causa": "error_conexion"})
        return False
