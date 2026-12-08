from collections.abc import Callable
from dataclasses import replace
from datetime import datetime, timedelta
from uuid import uuid4

from rescate.identity_access.application.puertos import RepositorioIdentidad, Seguridad
from rescate.identity_access.domain.identidad import Sesion, Usuario, normalizar_correo
from rescate.shared.contratos.unidad_de_trabajo import FabricaUnidadDeTrabajo, UnidadDeTrabajo
from rescate.shared.errores import DatosInvalidos, NoAutenticado


class ServicioIdentidad:
    def __init__(
        self,
        fabrica: FabricaUnidadDeTrabajo,
        repositorio: RepositorioIdentidad,
        seguridad: Seguridad,
        reloj: Callable[[], datetime],
    ):
        self.fabrica = fabrica
        self.repositorio = repositorio
        self.seguridad = seguridad
        self.reloj = reloj

    def registrar(self, correo: str, nombre: str, contrasena: str) -> Usuario:
        correo = normalizar_correo(correo)
        if not nombre.strip() or not contrasena:
            raise DatosInvalidos("registro_invalido", "Nombre y contraseña son obligatorios")
        usuario = Usuario(str(uuid4()), correo, nombre.strip(), self.seguridad.hash(contrasena))
        with self.fabrica() as uow:
            self.repositorio.agregar_usuario(uow, usuario)
        return usuario

    def iniciar(self, correo: str, contrasena: str) -> tuple[str, Sesion]:
        # Una cadena de correo mal formada también se trata como credencial inexistente.
        correo = correo.strip().lower()
        with self.fabrica() as uow:
            usuario = self.repositorio.por_correo(uow, correo)
            correcta = self.seguridad.verificar(
                contrasena, usuario.hash_credencial if usuario else None
            )
            if not correcta or usuario is None or usuario.estado != "Activo":
                raise NoAutenticado("credenciales_invalidas", "Credenciales inválidas")
            ahora = self.reloj()
            sesion = Sesion(str(uuid4()), usuario.id, ahora, ahora + timedelta(minutes=30))
            token = self.seguridad.emitir(usuario.id, sesion)
            self.repositorio.guardar_sesion(uow, sesion)
        return token, sesion

    def _validar(self, uow: UnidadDeTrabajo, token: str) -> tuple[Usuario, Sesion]:
        usuario_id, sesion_id, expira, creada = self.seguridad.leer(token)
        sesion = self.repositorio.sesion(uow, sesion_id)
        usuario = self.repositorio.por_id(uow, usuario_id)
        if (
            sesion is None
            or usuario is None
            or sesion.usuario_id != usuario_id
            or not sesion.vigente(self.reloj())
            or sesion.expira_en.timestamp() != expira
            or sesion.creada_en.timestamp() != creada
            or usuario.estado != "Activo"
        ):
            raise NoAutenticado("sesion_invalida", "Sesión inválida")
        return usuario, sesion

    def autenticar(self, token: str) -> Usuario:
        with self.fabrica() as uow:
            usuario, _ = self._validar(uow, token)
        return usuario

    def cerrar(self, token: str) -> None:
        with self.fabrica() as uow:
            _, sesion = self._validar(uow, token)
            self.repositorio.guardar_sesion(uow, replace(sesion, revocada_en=self.reloj()))
