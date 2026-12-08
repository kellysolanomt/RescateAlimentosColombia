from uuid import UUID

from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from rescate.identity_access.application.actor import ResolverActor
from rescate.shared.contratos.autorizacion import Actor
from rescate.shared.errores import NoAutenticado

_bearer = HTTPBearer(auto_error=False)


def crear_proveedor_actor(servicio: ResolverActor):
    def obtener_actor(
        credencial: HTTPAuthorizationCredentials | None = Depends(_bearer),
        organizacion_id: UUID | None = Header(default=None, alias="X-Organizacion-Id"),
    ) -> Actor:
        if credencial is None:
            raise NoAutenticado("sesion_invalida", "Sesión inválida")
        return servicio.resolver(
            credencial.credentials, str(organizacion_id) if organizacion_id is not None else None
        )

    return obtener_actor
