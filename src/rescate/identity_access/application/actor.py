"""Resuelve identidad y representación actuales, sin aceptar perfiles declarados."""

from rescate.shared.contratos.autorizacion import Actor, Perfil
from rescate.shared.errores import DatosInvalidos, NoAutenticado, NoAutorizado


class ResolverActor:
    def __init__(self, identidad, fabrica, identidades, organizaciones):
        self.identidad = identidad
        self.fabrica = fabrica
        self.identidades = identidades
        self.organizaciones = organizaciones

    def resolver(self, token: str, organizacion_id: str | None = None) -> Actor:
        autenticado = self.identidad.autenticar(token)
        with self.fabrica() as uow:
            usuario = self.identidades.por_id(uow, autenticado.id)
            if usuario is None or usuario.estado != "Activo":
                raise NoAutenticado("sesion_invalida", "Sesión inválida")
            if organizacion_id is None:
                if usuario.administrador_global:
                    return Actor(usuario.id, "", Perfil.ADMINISTRADOR)
                raise DatosInvalidos("organizacion_requerida", "Seleccione X-Organizacion-Id")
            org = self.organizaciones.obtener(uow, organizacion_id)
            if org is None or not any(
                m.usuario_id == usuario.id and m.activa and m.rol == org.perfil.value
                for m in org.membresias
            ):
                raise NoAutorizado("sin_membresia", "Representación no habilitada")
            return Actor(usuario.id, org.id, Perfil(org.perfil.value))
