"""Casos de uso de auditoría: asentar eventos y consultar el expediente (RF-CUM-01, 02)."""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from uuid import uuid4

from rescate.compliance_traceability.application.puertos import RepositorioAuditoria
from rescate.compliance_traceability.domain.auditoria import (
    HUELLA_GENESIS,
    Integridad,
    RegistroAuditoria,
    es_auditable,
    registro_consulta_denegada,
    registro_de_evento,
    verificar_cadena,
)
from rescate.shared.contratos.autorizacion import Accion, Actor, Perfil, PuertoAutorizacion
from rescate.shared.contratos.unidad_de_trabajo import FabricaUnidadDeTrabajo
from rescate.shared.errores import NoAutorizado, NoEncontrado
from rescate.shared.eventos import EventoDominio

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Expediente:
    identificador: str
    registros: tuple[RegistroAuditoria, ...]
    integridad: Integridad


class ServicioAuditoria:
    def __init__(
        self,
        unidad_de_trabajo: FabricaUnidadDeTrabajo,
        repositorio: RepositorioAuditoria,
        autorizacion: PuertoAutorizacion,
        reloj: Callable[[], datetime],
    ):
        self._uow = unidad_de_trabajo
        self._repo = repositorio
        self._autorizacion = autorizacion
        self._reloj = reloj

    def _encadenar(self, uow, crear: Callable[[str], RegistroAuditoria]) -> RegistroAuditoria:
        anterior = self._repo.ultima_huella(uow) or HUELLA_GENESIS
        return self._repo.agregar(uow, crear(anterior))

    def asentar_evento(self, evento: EventoDominio) -> RegistroAuditoria | None:
        """Manejador del bus. Si falla, el outbox del emisor reintenta (research R1)."""
        if not es_auditable(evento):
            return None
        with self._uow() as uow:
            self._repo.bloquear_cadena(uow)
            if self._repo.existe(uow, evento.id_evento):  # RN-07, I-AUD-2
                log.info(
                    "evento_ya_auditado",
                    extra={"idEvento": evento.id_evento, "tipo": evento.tipo},
                )
                return None
            registro = self._encadenar(
                uow, lambda anterior: registro_de_evento(evento, self._reloj(), anterior)
            )
        log.info(
            "evento_auditado",
            extra={
                "idEvento": evento.id_evento,
                "tipo": evento.tipo,
                "secuencia": registro.secuencia,
            },
        )
        return registro

    def _es_administrador(self, actor: Actor) -> bool:
        if actor.perfil is not Perfil.ADMINISTRADOR:
            return False
        self._autorizacion.autorizar(actor, Accion.ADMINISTRAR).exigir()
        return True

    def _negar(self, actor: Actor, identificador: str) -> NoAutorizado:
        """Asienta la consulta negada en su propia transacción y devuelve el error."""
        with self._uow() as uow:
            self._repo.bloquear_cadena(uow)
            self._encadenar(
                uow,
                lambda anterior: registro_consulta_denegada(
                    str(uuid4()),
                    identificador,
                    actor.usuario_id,
                    actor.organizacion_id,
                    actor.perfil.value,
                    self._reloj(),
                    anterior,
                ),
            )
        log.warning(
            "consulta_expediente_denegada",
            extra={"identificador": identificador, "organizacionId": actor.organizacion_id},
        )
        return NoAutorizado("no_participante", "La organización no participa en este expediente")

    def consultar_expediente(self, actor: Actor, identificador: str) -> Expediente:
        """Administrador: todo. Otra organización: solo si participa (research R5)."""
        administrador = self._es_administrador(actor)
        with self._uow() as uow:
            registros = self._repo.buscar_por_referencia(uow, identificador)
            cadena = self._repo.todos_en_orden(uow)
        if administrador:
            if not registros:
                raise NoEncontrado("expediente_no_encontrado", "No hay registros con ese id")
            visibles = registros
        else:
            visibles = [r for r in registros if actor.organizacion_id in r.participantes]
            if not visibles:  # también si no existe: no se revela la existencia
                raise self._negar(actor, identificador)
        integridad = verificar_cadena(cadena)
        if not integridad.integra:
            log.error(
                "cadena_auditoria_rota",
                extra={"primerRegistroRoto": integridad.primer_registro_roto},
            )
        log.info(
            "expediente_consultado",
            extra={"identificador": identificador, "registros": len(visibles)},
        )
        return Expediente(identificador, tuple(visibles), integridad)
