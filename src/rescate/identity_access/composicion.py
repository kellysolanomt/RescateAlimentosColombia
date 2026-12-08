"""Composición IAM: cuenta, expediente y proveedor de Actor autenticado."""

import logging
import os
import secrets

from rescate.identity_access.adapters.actor import crear_proveedor_actor
from rescate.identity_access.adapters.api import crear_router
from rescate.identity_access.adapters.organizaciones_api import (
    crear_router as crear_router_organizaciones,
)
from rescate.identity_access.adapters.persistence.identidad import RepositorioIdentidadSql
from rescate.identity_access.adapters.persistence.memoria import RepositorioIdentidadMemoria
from rescate.identity_access.adapters.persistence.organizaciones import RepositorioOrganizacionesSql
from rescate.identity_access.adapters.persistence.organizaciones_memoria import (
    RepositorioOrganizacionesMemoria,
)
from rescate.identity_access.adapters.security.credenciales import SeguridadIdentidad
from rescate.identity_access.application.actor import ResolverActor
from rescate.identity_access.application.autorizacion import ServicioAutorizacion
from rescate.identity_access.application.identidad import ServicioIdentidad
from rescate.identity_access.application.organizaciones import ServicioOrganizaciones

log = logging.getLogger(__name__)


def proveer(deps):
    clave = os.environ.get("IAM_JWT_KEY")
    if deps.configuracion.entorno == "produccion" and deps.configuracion.autenticacion != "iam":
        raise ValueError("IAM en producción requiere AUTENTICACION=iam")
    if deps.configuracion.entorno == "produccion" and (not clave or deps.motor is None):
        raise ValueError("IAM en producción requiere IAM_JWT_KEY y PostgreSQL")
    if not clave:
        log.warning("iam_clave_efimera", extra={"entorno": deps.configuracion.entorno})
    seguridad = SeguridadIdentidad(clave or secrets.token_urlsafe(48))
    repo = RepositorioIdentidadSql() if deps.motor is not None else RepositorioIdentidadMemoria()
    deps.extras["iam_identidad"] = ServicioIdentidad(
        deps.unidad_de_trabajo, repo, seguridad, deps.reloj
    )
    repo_org = (
        RepositorioOrganizacionesSql()
        if deps.motor is not None
        else RepositorioOrganizacionesMemoria()
    )
    deps.extras["iam_organizaciones"] = ServicioOrganizaciones(
        deps.unidad_de_trabajo, repo, repo_org, deps.reloj
    )
    if deps.configuracion.autenticacion == "iam":
        deps.obtener_actor = crear_proveedor_actor(
            ResolverActor(deps.extras["iam_identidad"], deps.unidad_de_trabajo, repo, repo_org)
        )
        deps.autorizacion = ServicioAutorizacion(deps.unidad_de_trabajo, repo, repo_org, deps.reloj)


def registrar(app, deps):
    app.include_router(crear_router(deps.extras["iam_identidad"]))
    app.include_router(
        crear_router_organizaciones(deps.extras["iam_organizaciones"], deps.extras["iam_identidad"])
    )
