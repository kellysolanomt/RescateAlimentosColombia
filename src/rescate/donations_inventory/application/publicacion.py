"""Publicación de una donación lote por lote (RF-DON-01; FR-001..003, FR-011).

- IAM autoriza `PUBLICAR` para toda la donación antes de tocar nada (FR-002): si niega,
  no se crea nada (ESC-DON-49).
- Cada lote se evalúa por separado: los válidos quedan Publicado con su `LotePublicado` y
  los demás en Borrador con sus motivos (T1 lote por lote, ESC-DON-48).
- Idempotencia por organización y `Idempotency-Key` con la huella del cuerpo (research R3).
- Un lote publicado a menos de 5 días de su fecha límite deja un aviso en la bandeja y
  `AlertaVencimientoEmitida` en la misma transacción (RF-DON-06, research R8).
- No llama a CUM (FR-003, RN-09).
"""

import hashlib
import json
import logging
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4

from rescate.donations_inventory.application.puertos import Repositorios
from rescate.donations_inventory.domain.aviso import ALERTA_VENCIMIENTO, Aviso
from rescate.donations_inventory.domain.donacion import (
    Donacion,
    PuntoRecogida,
    SolicitudPublicacion,
)
from rescate.donations_inventory.domain.errores import ClaveIdempotenciaReutilizada
from rescate.donations_inventory.domain.lote import DatosLote, EstadoLote, Lote, crear_lote
from rescate.shared.contratos.autorizacion import Accion, Actor, PuertoAutorizacion
from rescate.shared.contratos.unidad_de_trabajo import FabricaUnidadDeTrabajo, UnidadDeTrabajo
from rescate.shared.eventos import EventoDominio

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class SolicitudDonacion:
    direccion: str
    municipio: str
    lotes: tuple[DatosLote, ...]


@dataclass(frozen=True)
class ResultadoLote:
    lote_id: str
    estado: EstadoLote
    motivos: tuple[str, ...]
    alerta_vencimiento: bool


@dataclass(frozen=True)
class ResultadoPublicacion:
    donacion_id: str
    publicada_en: datetime | None
    lotes: tuple[ResultadoLote, ...]
    nueva: bool  # False si es un reintento con la misma clave (HTTP 200)


def _canonico(valor):
    if isinstance(valor, Decimal):
        return str(valor)
    if isinstance(valor, datetime):
        return valor.astimezone(UTC).isoformat()
    if isinstance(valor, date):
        return valor.isoformat()
    raise TypeError(type(valor).__name__)


def huella(solicitud: SolicitudDonacion) -> str:
    """SHA-256 del cuerpo canónico: claves ordenadas, Decimal y fechas en texto."""
    texto = json.dumps(asdict(solicitud), sort_keys=True, default=_canonico)
    return hashlib.sha256(texto.encode()).hexdigest()


def _resultado(lote: Lote) -> ResultadoLote:
    return ResultadoLote(lote.id, lote.estado, lote.motivos, lote.alertado)


class ServicioPublicacion:
    def __init__(
        self,
        unidad_de_trabajo: FabricaUnidadDeTrabajo,
        autorizacion: PuertoAutorizacion,
        repos: Repositorios,
        reloj: Callable[[], datetime],
        generar_id: Callable[[], str] = lambda: str(uuid4()),
    ):
        self._uow = unidad_de_trabajo
        self._autorizacion = autorizacion
        self._repos = repos
        self._reloj = reloj
        self._generar_id = generar_id

    def publicar(
        self, actor: Actor, clave: str, solicitud: SolicitudDonacion
    ) -> ResultadoPublicacion:
        self._autorizacion.autorizar(actor, Accion.PUBLICAR).exigir()
        punto = PuntoRecogida(solicitud.direccion, solicitud.municipio)
        firma = huella(solicitud)
        with self._uow() as uow:
            self._repos.solicitudes.bloquear(uow, actor.organizacion_id, clave)
            previa = self._repos.solicitudes.obtener(uow, actor.organizacion_id, clave)
            if previa is not None:
                if previa.huella != firma:
                    raise ClaveIdempotenciaReutilizada(clave=clave)
                return self._leer(uow, previa.donacion_id)
            return self._crear(uow, actor, clave, firma, punto, solicitud)

    def _crear(
        self,
        uow: UnidadDeTrabajo,
        actor: Actor,
        clave: str,
        firma: str,
        punto: PuntoRecogida,
        solicitud: SolicitudDonacion,
    ) -> ResultadoPublicacion:
        ahora = self._reloj()
        donacion_id = self._generar_id()
        lotes = [
            crear_lote(
                datos,
                lote_id=self._generar_id(),
                donacion_id=donacion_id,
                donante_id=actor.organizacion_id,
                municipio=punto.municipio,
                ahora=ahora,
                declarante=actor.usuario_id,
            )
            for datos in solicitud.lotes
        ]
        # I-LOT-10 al publicar (research R8): la alerta se marca en el lote y nunca bloquea.
        lotes = [lote.marcar_alertado() if lote.requiere_alerta(ahora) else lote for lote in lotes]
        publicada = any(lote.estado is EstadoLote.PUBLICADO for lote in lotes)
        donacion = Donacion(
            donacion_id,
            actor.organizacion_id,
            punto,
            tuple(lote.id for lote in lotes),
            ahora,
            ahora if publicada else None,
        )
        self._repos.donaciones.guardar(uow, donacion)
        for lote in lotes:
            self._repos.lotes.guardar(uow, lote)
            if lote.estado is EstadoLote.PUBLICADO:
                self._lote_publicado(uow, lote, actor, ahora)
                log.info("don_lote_publicado", extra={"loteId": lote.id})
                if lote.alertado:
                    self._alerta(uow, lote, actor, ahora)
            else:
                log.info(
                    "don_lote_en_borrador", extra={"loteId": lote.id, "motivos": list(lote.motivos)}
                )
        self._repos.solicitudes.guardar(
            uow, SolicitudPublicacion(actor.organizacion_id, clave, firma, donacion_id, ahora)
        )
        return ResultadoPublicacion(
            donacion_id, donacion.publicada_en, tuple(_resultado(lote) for lote in lotes), True
        )

    def _lote_publicado(self, uow: UnidadDeTrabajo, lote: Lote, actor: Actor, ahora: datetime):
        uow.registrar_evento(
            EventoDominio(
                "LotePublicado",
                "DON",
                lote.id,
                {
                    "loteId": lote.id,
                    "donacionId": lote.donacion_id,
                    "donanteId": lote.donante_id,
                    "categoria": lote.categoria,
                    "unidad": lote.unidad,
                    "cantidad": lote.cantidad_total,
                    "plazoAprovechamiento": lote.plazo_aprovechamiento,
                    # En texto ISO: el outbox SQL serializa a JSON y no admite `date`.
                    "fechaLimite": lote.fecha_limite.isoformat(),
                    "tipoFecha": lote.tipo_fecha,
                    "municipio": lote.municipio,
                    "pesoUnitarioKg": lote.peso_unitario_kg,
                },
                actor_id=actor.usuario_id,
                ocurrido_en=ahora,
            )
        )

    def _alerta(self, uow: UnidadDeTrabajo, lote: Lote, actor: Actor, ahora: datetime):
        """Aviso en la bandeja y AlertaVencimientoEmitida en la misma transacción (R8)."""
        aviso = Aviso.de_lote(lote, ALERTA_VENCIMIENTO, aviso_id=self._generar_id(), ahora=ahora)
        if not self._repos.avisos.agregar(uow, aviso):
            return  # FR-017: ya había uno de ese tipo para el lote
        uow.registrar_evento(
            EventoDominio(
                "AlertaVencimientoEmitida",
                "DON",
                lote.id,
                {
                    "loteId": lote.id,
                    "donanteId": lote.donante_id,
                    "tipoAlerta": ALERTA_VENCIMIENTO,
                    "fechaLimite": lote.fecha_limite.isoformat(),
                    "tipoFecha": lote.tipo_fecha,
                    "disponible": aviso.disponible,
                },
                actor_id=actor.usuario_id,
                ocurrido_en=ahora,
            )
        )
        log.info("don_alerta_vencimiento", extra={"loteId": lote.id, "tipo": ALERTA_VENCIMIENTO})

    def _leer(self, uow: UnidadDeTrabajo, donacion_id: str) -> ResultadoPublicacion:
        """El reintento devuelve la donación original en su estado actual."""
        donacion = self._repos.donaciones.obtener(uow, donacion_id)
        lotes = tuple(
            _resultado(self._repos.lotes.obtener(uow, lote_id)) for lote_id in donacion.lotes
        )
        return ResultadoPublicacion(donacion.id, donacion.publicada_en, lotes, False)
