from sqlalchemy import text

from rescate.shared.errores import Conflicto, NoEncontrado


class InicializacionSql:
    def inicializar(self, uow, correo, instante):
        # Serializa dos comandos e impide escrituras concurrentes de usuarios
        # durante esta operación excepcional; el marcador sobrevive a bajas futuras.
        uow.conexion.execute(text("LOCK TABLE iam.usuarios IN SHARE ROW EXCLUSIVE MODE"))
        existe = uow.conexion.execute(
            text(
                "SELECT EXISTS (SELECT 1 FROM iam.administracion_inicial) "
                "OR EXISTS (SELECT 1 FROM iam.usuarios WHERE administrador_global)"
            )
        ).scalar_one()
        if existe:
            raise Conflicto("administracion_ya_inicializada")
        id = uow.conexion.execute(
            text(
                "SELECT id FROM iam.usuarios WHERE correo_normalizado=:correo AND estado='Activo'"
            ),
            {"correo": correo},
        ).scalar_one_or_none()
        if id is None:
            raise NoEncontrado("cuenta_activa_requerida")
        uow.conexion.execute(
            text(
                "INSERT INTO iam.administracion_inicial (unica,usuario_id,ocurrido_en) "
                "VALUES (true,:id,:instante)"
            ),
            {"id": id, "instante": instante},
        )
        uow.conexion.execute(
            text("UPDATE iam.usuarios SET administrador_global=true WHERE id=:id"), {"id": id}
        )
        return str(id)
