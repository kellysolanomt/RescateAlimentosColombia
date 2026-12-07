"""Primer incremento: cuenta y sesión; autorización organizacional aún pendiente."""

import os
import secrets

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
from rescate.identity_access.application.identidad import ServicioIdentidad
from rescate.identity_access.application.organizaciones import ServicioOrganizaciones
from rescate.shared.errores import NoDisponible


def proveer(deps):
    clave = os.environ.get("IAM_JWT_KEY")
    if deps.configuracion.entorno == "produccion" and (not clave or deps.motor is None):
        raise ValueError("IAM en producción requiere IAM_JWT_KEY y PostgreSQL")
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
        # No heredar accidentalmente la autorización fake mientras falta US3.
        deps.obtener_actor = _actor_pendiente
        deps.autorizacion = _AutorizacionPendiente()


def _actor_pendiente():
    raise NoDisponible("iam_autorizacion_pendiente", "Autorización organizacional no integrada")


class _AutorizacionPendiente:
    def autorizar(self, actor, accion, referencia=None):
        raise NoDisponible("iam_autorizacion_pendiente", "Autorización organizacional no integrada")


def registrar(app, deps):
    app.include_router(crear_router(deps.extras["iam_identidad"]))
    app.include_router(
        crear_router_organizaciones(deps.extras["iam_organizaciones"], deps.extras["iam_identidad"])
    )
