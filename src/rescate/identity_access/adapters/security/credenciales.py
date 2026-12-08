"""Argon2 mediante pwdlib y JWT firmado; la vigencia la comprueba la aplicación."""

import secrets
from uuid import UUID

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from rescate.identity_access.domain.identidad import Sesion
from rescate.shared.errores import NoAutenticado

_EMISOR = "rescate-iam"
_AUDIENCIA = "rescate-api"


class SeguridadIdentidad:
    def __init__(self, clave: str):
        if len(clave.encode("utf-8")) < 32:
            raise ValueError("IAM_JWT_KEY requiere al menos 32 bytes")
        self._clave = clave
        self._passwords = PasswordHash.recommended()
        self._dummy = self._passwords.hash(secrets.token_urlsafe(32))

    def hash(self, contrasena: str) -> str:
        return self._passwords.hash(contrasena)

    def verificar(self, contrasena: str, hash_credencial: str | None) -> bool:
        try:
            resultado = self._passwords.verify(contrasena, hash_credencial or self._dummy)
            return resultado and hash_credencial is not None
        except UnknownHashError:
            # Persistencia inconsistente no se interpreta como una contraseña correcta.
            return False

    def emitir(self, usuario_id: str, sesion: Sesion) -> str:
        return jwt.encode(
            {
                "sub": usuario_id,
                "sid": sesion.id,
                "iat": sesion.creada_en.timestamp(),
                "exp": sesion.expira_en.timestamp(),
                "iss": _EMISOR,
                "aud": _AUDIENCIA,
            },
            self._clave,
            algorithm="HS256",
        )

    def leer(self, token: str) -> tuple[str, str, float, float]:
        try:
            datos = jwt.decode(
                token,
                self._clave,
                algorithms=["HS256"],
                issuer=_EMISOR,
                audience=_AUDIENCIA,
                options={
                    "require": ["sub", "sid", "exp", "iat", "iss", "aud"],
                    # La aplicación usa el reloj inyectado y contrasta las fechas con
                    # la sesión persistida; esto permite verificar el límite exacto.
                    "verify_exp": False,
                    "verify_iat": False,
                },
            )
            if (
                not isinstance(datos["sub"], str)
                or not isinstance(datos["sid"], str)
                or type(datos["exp"]) not in (int, float)
                or type(datos["iat"]) not in (int, float)
            ):
                raise ValueError("Claims inválidos")
            UUID(datos["sub"])
            UUID(datos["sid"])
            return datos["sub"], datos["sid"], datos["exp"], datos["iat"]
        except (jwt.InvalidTokenError, ValueError, TypeError) as error:
            raise NoAutenticado("sesion_invalida", "Sesión inválida") from error
