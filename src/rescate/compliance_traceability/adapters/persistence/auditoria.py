"""Repositorios de la cadena de auditoría: PostgreSQL y memoria (research R3, R4)."""

import json

from sqlalchemy import text

from rescate.compliance_traceability.domain.auditoria import RegistroAuditoria
from rescate.shared.contratos.unidad_de_trabajo import UnidadDeTrabajo

_CANDADO_CADENA = 727_004  # pg_advisory_xact_lock propio de CUM


def _registro(fila) -> RegistroAuditoria:
    return RegistroAuditoria.desde_contenido(
        fila.contenido, fila.huella_anterior, fila.huella, fila.secuencia
    )


_COLUMNAS = "secuencia, contenido, huella_anterior, huella"


class RepositorioAuditoriaSql:
    def bloquear_cadena(self, uow: UnidadDeTrabajo) -> None:
        uow.conexion.execute(text("SELECT pg_advisory_xact_lock(:c)"), {"c": _CANDADO_CADENA})

    def existe(self, uow: UnidadDeTrabajo, id_evento: str) -> bool:
        return (
            uow.conexion.execute(
                text("SELECT 1 FROM cum.registro_auditoria WHERE id_evento = :id"),
                {"id": id_evento},
            ).first()
            is not None
        )

    def ultima_huella(self, uow: UnidadDeTrabajo) -> str | None:
        return uow.conexion.execute(
            text("SELECT huella FROM cum.registro_auditoria ORDER BY secuencia DESC LIMIT 1")
        ).scalar_one_or_none()

    def agregar(self, uow: UnidadDeTrabajo, registro: RegistroAuditoria) -> RegistroAuditoria:
        secuencia = uow.conexion.execute(
            text(
                """
                INSERT INTO cum.registro_auditoria
                    (id_evento, referencias, participantes, contenido, huella_anterior, huella)
                VALUES (:id, :referencias, :participantes, CAST(:contenido AS jsonb),
                        :anterior, :huella)
                RETURNING secuencia
                """
            ),
            {
                "id": registro.id_evento,
                "referencias": list(registro.referencias),
                "participantes": list(registro.participantes),
                "contenido": json.dumps(registro.contenido(), ensure_ascii=False),
                "anterior": registro.huella_anterior,
                "huella": registro.huella,
            },
        ).scalar_one()
        return registro.con_secuencia(secuencia)

    def buscar_por_referencia(
        self, uow: UnidadDeTrabajo, identificador: str
    ) -> list[RegistroAuditoria]:
        filas = uow.conexion.execute(
            text(
                f"SELECT {_COLUMNAS} FROM cum.registro_auditoria "
                "WHERE referencias @> ARRAY[CAST(:id AS text)] ORDER BY secuencia"
            ),
            {"id": identificador},
        )
        return [_registro(f) for f in filas]

    def todos_en_orden(self, uow: UnidadDeTrabajo) -> list[RegistroAuditoria]:
        filas = uow.conexion.execute(
            text(f"SELECT {_COLUMNAS} FROM cum.registro_auditoria ORDER BY secuencia")
        )
        return [_registro(f) for f in filas]


class RepositorioAuditoriaEnMemoria:
    """La unidad de trabajo en memoria ya serializa las transacciones con su candado."""

    def __init__(self) -> None:
        self.registros: list[RegistroAuditoria] = []

    def bloquear_cadena(self, uow: UnidadDeTrabajo) -> None:
        return None

    def existe(self, uow: UnidadDeTrabajo, id_evento: str) -> bool:
        return any(r.id_evento == id_evento for r in self.registros)

    def ultima_huella(self, uow: UnidadDeTrabajo) -> str | None:
        return self.registros[-1].huella if self.registros else None

    def agregar(self, uow: UnidadDeTrabajo, registro: RegistroAuditoria) -> RegistroAuditoria:
        guardado = registro.con_secuencia(len(self.registros) + 1)
        self.registros.append(guardado)
        uow.al_revertir(lambda: self.registros.remove(guardado))
        return guardado

    def buscar_por_referencia(
        self, uow: UnidadDeTrabajo, identificador: str
    ) -> list[RegistroAuditoria]:
        return [r for r in self.registros if identificador in r.referencias]

    def todos_en_orden(self, uow: UnidadDeTrabajo) -> list[RegistroAuditoria]:
        return list(self.registros)
