"""Punto de composición de la aplicación (monolito modular, ADR-001).

Ejecutar: `uvicorn --factory rescate.main:create_app`.

Cada contexto se conecta con un módulo `rescate.<contexto>.composicion` que puede
definir dos funciones; main.py las llama sin conocer el interior del contexto:

    def proveer(deps: Dependencias) -> None:
        # Opcional. Reemplaza en `deps` los puertos que el contexto implementa
        # (IAM: autorizacion y obtener_actor; DON: inventario). Se llama antes que registrar.

    def registrar(app: FastAPI, deps: Dependencias) -> None:
        # Monta el router del contexto y suscribe sus manejadores en deps.bus.

Agregar un contexto no requiere editar este archivo.
"""

import asyncio
import importlib
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

from rescate.shared.api import cuerpo_error, instalar_http_comun
from rescate.shared.bd import bd_disponible, crear_motor
from rescate.shared.config import Configuracion, configuracion
from rescate.shared.dependencias import Dependencias, construir
from rescate.shared.logs import configurar_logs

log = logging.getLogger("rescate")

CONTEXTOS = (
    "identity_access",
    "donations_inventory",
    "reservations_logistics",
    "compliance_traceability",
)


def _composiciones() -> list:
    modulos = []
    for contexto in CONTEXTOS:
        nombre = f"rescate.{contexto}.composicion"
        try:
            modulos.append(importlib.import_module(nombre))
        except ModuleNotFoundError as error:
            if error.name != nombre:
                raise
            log.info("contexto_sin_composicion", extra={"contexto": contexto})
    return modulos


async def _ciclo_outbox(deps: Dependencias, intervalo: float) -> None:
    while True:
        try:
            await run_in_threadpool(deps.publicador.publicar_pendientes)
        except Exception:
            log.exception("outbox_fallo_publicacion")
        await asyncio.sleep(intervalo)


def create_app(cfg: Configuracion | None = None, deps: Dependencias | None = None) -> FastAPI:
    cfg = cfg or configuracion()
    configurar_logs(cfg.nivel_log)
    if deps is None:
        deps = construir(cfg, crear_motor(cfg) if cfg.database_url else None)

    @asynccontextmanager
    async def ciclo_de_vida(app: FastAPI):
        tarea = None
        if cfg.outbox_intervalo_s > 0:
            tarea = asyncio.create_task(_ciclo_outbox(deps, cfg.outbox_intervalo_s))
        log.info("aplicacion_iniciada", extra={"entorno": cfg.entorno, "bd": bool(deps.motor)})
        yield
        if tarea:
            tarea.cancel()
        if deps.motor is not None:
            deps.motor.dispose()

    app = FastAPI(
        title="RescateAlimentos Colombia",
        version="0.2.0",
        lifespan=ciclo_de_vida,
    )
    app.state.deps = deps
    instalar_http_comun(app)

    @app.get("/salud", tags=["Operación"])
    def salud() -> dict:
        """Vivacidad: el proceso responde."""
        return {"estado": "ok"}

    @app.get("/salud/lista", tags=["Operación"])
    def lista():
        """Preparación: la base de datos responde (si está configurada)."""
        if deps.motor is not None and not bd_disponible(deps.motor):
            return JSONResponse(
                cuerpo_error("base_de_datos_no_disponible", "La base de datos no responde"),
                status_code=503,
            )
        return {"estado": "lista", "bd": "postgresql" if deps.motor else "memoria"}

    composiciones = _composiciones()
    for modulo in composiciones:
        if hasattr(modulo, "proveer"):
            modulo.proveer(deps)
    for modulo in composiciones:
        if hasattr(modulo, "registrar"):
            modulo.registrar(app, deps)
    return app
