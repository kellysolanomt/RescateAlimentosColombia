from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from rescate.identity_access.domain.identidad import Sesion, Usuario
from rescate.shared.errores import Conflicto


def _usuario(fila):
    if fila is None:
        return None
    return Usuario(
        str(fila["id"]),
        fila["correo_normalizado"],
        fila["nombre"],
        fila["hash_credencial"],
        fila["estado"],
        fila["administrador_global"],
    )


class RepositorioIdentidadSql:
    def por_correo(self, uow, correo):
        fila = (
            uow.conexion.execute(
                text("SELECT * FROM iam.usuarios WHERE correo_normalizado = :correo"),
                {"correo": correo},
            )
            .mappings()
            .first()
        )
        return _usuario(fila)

    def por_id(self, uow, usuario_id):
        fila = (
            uow.conexion.execute(
                text("SELECT * FROM iam.usuarios WHERE id = :id"), {"id": usuario_id}
            )
            .mappings()
            .first()
        )
        return _usuario(fila)

    def agregar_usuario(self, uow, usuario):
        try:
            uow.conexion.execute(
                text(
                    "INSERT INTO iam.usuarios "
                    "(id, correo_normalizado, nombre, hash_credencial) "
                    "VALUES (:id, :correo, :nombre, :hash)"
                ),
                {
                    "id": usuario.id,
                    "correo": usuario.correo,
                    "nombre": usuario.nombre,
                    "hash": usuario.hash_credencial,
                },
            )
        except IntegrityError as error:
            diagnostico = getattr(error.orig, "diag", None)
            if getattr(diagnostico, "constraint_name", None) == "iam_usuarios_correo_uq":
                raise Conflicto("correo_duplicado") from error
            raise

    def guardar_sesion(self, uow, sesion):
        uow.conexion.execute(
            text(
                "INSERT INTO iam.sesiones (id, usuario_id, creada_en, expira_en, revocada_en) "
                "VALUES (:id, :usuario, :creada, :expira, :revocada) "
                "ON CONFLICT (id) DO UPDATE SET revocada_en = EXCLUDED.revocada_en"
            ),
            {
                "id": sesion.id,
                "usuario": sesion.usuario_id,
                "creada": sesion.creada_en,
                "expira": sesion.expira_en,
                "revocada": sesion.revocada_en,
            },
        )

    def sesion(self, uow, sesion_id):
        fila = (
            uow.conexion.execute(
                text("SELECT * FROM iam.sesiones WHERE id = :id"), {"id": sesion_id}
            )
            .mappings()
            .first()
        )
        if fila is None:
            return None
        return Sesion(
            str(fila["id"]),
            str(fila["usuario_id"]),
            fila["creada_en"],
            fila["expira_en"],
            fila["revocada_en"],
        )
