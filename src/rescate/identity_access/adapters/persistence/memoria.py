"""Doble transaccional: el candado pertenece a la UoW compartida."""

from rescate.identity_access.domain.identidad import Sesion, Usuario
from rescate.shared.errores import Conflicto


class RepositorioIdentidadMemoria:
    def __init__(self):
        self.usuarios: dict[str, Usuario] = {}
        self.sesiones: dict[str, Sesion] = {}

    def por_correo(self, uow, correo):
        return next((u for u in self.usuarios.values() if u.correo == correo), None)

    def por_id(self, uow, usuario_id):
        return self.usuarios.get(usuario_id)

    def agregar_usuario(self, uow, usuario):
        if self.por_correo(uow, usuario.correo) is not None:
            raise Conflicto("correo_duplicado")
        self.usuarios[usuario.id] = usuario
        uow.al_revertir(lambda: self.usuarios.pop(usuario.id, None))

    def guardar_sesion(self, uow, sesion):
        anterior = self.sesiones.get(sesion.id)
        self.sesiones[sesion.id] = sesion

        def revertir():
            if anterior is None:
                self.sesiones.pop(sesion.id, None)
            else:
                self.sesiones[sesion.id] = anterior

        uow.al_revertir(revertir)

    def sesion(self, uow, sesion_id):
        return self.sesiones.get(sesion_id)
