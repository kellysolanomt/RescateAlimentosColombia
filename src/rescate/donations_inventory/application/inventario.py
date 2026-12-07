"""ServicioInventario: implementación real del contrato GestionInventario (RF-DON-02..04).

Recibe la unidad de trabajo de RES, así que cada cambio y su evento quedan en la misma
transacción que la reserva (FR-011): si RES falla después, no queda nada (ESC-DON-42).
El orden de validación es el de research R2 y contracts/puertos.md, el mismo del fake.
"""

import logging
from collections.abc import Callable
from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from rescate.donations_inventory.application.puertos import RepositorioLotes
from rescate.donations_inventory.domain.errores import ClaveIdempotenciaReutilizada
from rescate.donations_inventory.domain.lote import Asignacion, EstadoAsignacion, Lote
from rescate.shared.contratos.inventario import (
    Asignacion as AsignacionContrato,
)
from rescate.shared.contratos.inventario import (
    AsignacionNoComprometida,
    AsignacionNoEncontrada,
    InventarioInsuficiente,
    LoteNoElegible,
    LoteNoEncontrado,
    LoteNoVigente,
    ResultadoConsumo,
    ResultadoLiberacion,
)
from rescate.shared.contratos.unidad_de_trabajo import UnidadDeTrabajo
from rescate.shared.errores import DatosInvalidos
from rescate.shared.eventos import EventoDominio

log = logging.getLogger(__name__)


def _contrato(asignacion: Asignacion, lote: Lote) -> AsignacionContrato:
    return AsignacionContrato(
        asignacion_id=asignacion.id,
        lote_id=lote.id,
        reserva_id=asignacion.reserva_id,
        donante_id=lote.donante_id,
        cantidad=asignacion.cantidad,
        unidad=lote.unidad,
        inicio_recogida=lote.ventana.inicio,
        fin_recogida=lote.ventana.fin,
        plazo_aprovechamiento=lote.plazo_aprovechamiento,
    )


class ServicioInventario:
    def __init__(
        self,
        lotes: RepositorioLotes,
        reloj: Callable[[], datetime],
        generar_id: Callable[[], str] = lambda: str(uuid4()),
    ):
        self.lotes = lotes
        self._reloj = reloj
        self._generar_id = generar_id

    def _evento(self, uow: UnidadDeTrabajo, tipo: str, lote: Lote, ahora: datetime, **datos):
        uow.registrar_evento(
            EventoDominio(
                tipo,
                "DON",
                lote.id,
                {"loteId": lote.id, "donanteId": lote.donante_id, **datos},
                ocurrido_en=ahora,
            )
        )

    def comprometer(
        self,
        uow: UnidadDeTrabajo,
        lote_id: str,
        reserva_id: str,
        cantidad: Decimal,
        clave_idempotencia: str,
    ) -> AsignacionContrato:
        ahora = self._reloj()
        self.lotes.bloquear_clave(uow, reserva_id, clave_idempotencia)
        previa = self.lotes.buscar_asignacion_por_clave(uow, reserva_id, clave_idempotencia)
        if previa is not None:
            if not previa.es_reintento(lote_id, cantidad):
                raise ClaveIdempotenciaReutilizada(reservaId=reserva_id)
            return _contrato(previa, self.lotes.obtener(uow, previa.lote_id))
        lote = self.lotes.obtener_para_actualizar(uow, lote_id)
        if lote is None:
            raise LoteNoEncontrado(lote_id)
        if not lote.elegible(ahora):
            raise LoteNoElegible(lote_id)
        if cantidad <= 0:
            raise DatosInvalidos("cantidad_invalida")
        if cantidad > lote.disponible:
            raise InventarioInsuficiente(lote_id, lote.disponible)

        nuevo = lote.comprometer(cantidad)
        asignacion = Asignacion.nueva(
            self._generar_id(), lote_id, reserva_id, clave_idempotencia, cantidad, ahora
        )
        self.lotes.guardar(uow, nuevo)
        self.lotes.guardar_asignacion(uow, asignacion)
        self._evento(
            uow,
            "InventarioComprometido",
            nuevo,
            ahora,
            asignacionId=asignacion.id,
            reservaId=reserva_id,
            cantidad=cantidad,
            unidad=nuevo.unidad,
            disponibleRestante=nuevo.disponible,
            estadoNuevo=nuevo.estado.value,
        )
        log.info(
            "don_inventario_comprometido",
            extra={"loteId": lote_id, "asignacionId": asignacion.id, "cantidad": str(cantidad)},
        )
        return _contrato(asignacion, nuevo)

    def _comprometida(self, uow: UnidadDeTrabajo, asignacion_id: str) -> tuple[Asignacion, Lote]:
        asignacion = self.lotes.obtener_asignacion_para_actualizar(uow, asignacion_id)
        if asignacion is None:
            raise AsignacionNoEncontrada(asignacion_id)
        if asignacion.estado is not EstadoAsignacion.COMPROMETIDA:
            raise AsignacionNoComprometida(asignacion_id)
        return asignacion, self.lotes.obtener_para_actualizar(uow, asignacion.lote_id)

    def liberar(self, uow: UnidadDeTrabajo, asignacion_id: str) -> ResultadoLiberacion:
        ahora = self._reloj()
        asignacion, lote = self._comprometida(uow, asignacion_id)
        nuevo, volvio = lote.liberar(asignacion.cantidad, ahora)
        self.lotes.guardar(uow, nuevo)
        self.lotes.guardar_asignacion(uow, asignacion.liberar(volvio, ahora))
        self._evento(
            uow,
            "InventarioLiberado",
            nuevo,
            ahora,
            asignacionId=asignacion.id,
            reservaId=asignacion.reserva_id,
            cantidad=asignacion.cantidad,
            unidad=nuevo.unidad,
            volvioAlDisponible=volvio,
            estadoNuevo=nuevo.estado.value,
        )
        log.info(
            "don_inventario_liberado",
            extra={"loteId": lote.id, "asignacionId": asignacion.id, "volvio": volvio},
        )
        return ResultadoLiberacion(asignacion.id, asignacion.cantidad, volvio)

    def consumir(
        self, uow: UnidadDeTrabajo, asignacion_id: str, cantidad_entregada: Decimal
    ) -> ResultadoConsumo:
        ahora = self._reloj()
        asignacion, lote = self._comprometida(uow, asignacion_id)
        if not lote.vigente(ahora):
            raise LoteNoVigente(lote.id)
        if not 0 < cantidad_entregada <= asignacion.cantidad:
            raise DatosInvalidos("cantidad_invalida")
        nuevo = lote.consumir(asignacion.cantidad, cantidad_entregada)
        cerrada = asignacion.consumir(cantidad_entregada, ahora)
        self.lotes.guardar(uow, nuevo)
        self.lotes.guardar_asignacion(uow, cerrada)
        self._evento(
            uow,
            "InventarioConsumido",
            nuevo,
            ahora,
            asignacionId=asignacion.id,
            reservaId=asignacion.reserva_id,
            cantidadEntregada=cantidad_entregada,
            cantidadFaltante=cerrada.cantidad_faltante,
            unidad=nuevo.unidad,
        )
        log.info(
            "don_inventario_consumido",
            extra={"loteId": lote.id, "asignacionId": asignacion.id},
        )
        return ResultadoConsumo(asignacion.id, cantidad_entregada, cerrada.cantidad_faltante)
