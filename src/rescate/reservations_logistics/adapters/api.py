"""Router RES. El punto de composición aporta el servicio y la identidad."""
from datetime import datetime
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

from rescate.reservations_logistics.application.service import (
    Actor, ErrorReserva, Reserva, ServicioReservas,
)


class CrearReserva(BaseModel):
    loteId: str = Field(min_length=1)
    cantidad: Decimal = Field(gt=0)


class RegistrarRecogida(BaseModel):
    codigo: str = Field(min_length=1)
    cantidadEntregada: Decimal = Field(gt=0)
    condicionesConfirmadas: Literal[True]


class Novedad(BaseModel):
    tipo: str = Field(min_length=1)
    descripcion: str = Field(min_length=1)


class ConfirmarRecepcion(BaseModel):
    cantidadRecibida: Decimal = Field(ge=0)
    costoTransporte: Decimal = Field(ge=0)
    versionAvisoAceptada: str = Field(min_length=1)
    novedad: Novedad | None = None


class RespuestaReserva(BaseModel):
    reservaId: str
    loteId: str
    cantidadReservada: float
    unidad: str
    estado: Literal["activa", "cancelada", "expirada", "recogida", "cerrada"]
    venceEn: datetime
    cantidadEntregada: float | None = None
    cantidadFaltante: float | None = None
    cantidadRecibida: float | None = None


def respuesta(reserva: Reserva) -> dict:
    datos = {
        "reservaId": reserva.id,
        "loteId": reserva.lote,
        "cantidadReservada": reserva.cantidad,
        "unidad": reserva.asignacion.unidad,
        "estado": reserva.estado,
        "venceEn": reserva.vence,
    }
    if reserva.entregada is not None:
        datos.update(
            cantidadEntregada=reserva.entregada,
            cantidadFaltante=reserva.cantidad - reserva.entregada,
        )
    if reserva.recibida is not None:
        datos["cantidadRecibida"] = reserva.recibida
    return datos


def ejecutar(operacion, *argumentos):
    try:
        return respuesta(operacion(*argumentos))
    except ErrorReserva as error:
        codigo = str(error)
        if codigo in {"actor_no_habilitado", "actor_no_titular"}:
            estado = 403
        elif codigo == "reserva_no_encontrada":
            estado = 404
        elif codigo in {"cantidad_invalida", "clave_invalida", "reserva_invalida",
                        "aviso_no_aceptado", "novedad_requerida", "recogida_invalida"}:
            estado = 422
        elif codigo == "codigo_no_disponible":
            estado = 503
        else:
            estado = 409
        raise HTTPException(status_code=estado, detail={"codigo": codigo}) from error


def crear_router(servicio: ServicioReservas, obtener_actor) -> APIRouter:
    router = APIRouter(prefix="/reservas", tags=["Reservas"])
    actor_dep = Depends(obtener_actor)
    clave_dep = Header(alias="Idempotency-Key", min_length=1)

    @router.post("", status_code=201, operation_id="crearReserva",
                 response_model=RespuestaReserva, response_model_exclude_none=True)
    def crear(entrada: CrearReserva, actor: Actor = actor_dep, clave: str = clave_dep):
        return ejecutar(servicio.crear, actor, clave, entrada.loteId, entrada.cantidad)

    @router.post("/{reservaId}/cancelaciones", operation_id="cancelarReserva",
                 response_model=RespuestaReserva, response_model_exclude_none=True)
    def cancelar(reservaId: str, actor: Actor = actor_dep, clave: str = clave_dep):
        return ejecutar(servicio.cancelar, actor, clave, reservaId)

    @router.post("/{reservaId}/recogidas", operation_id="registrarRecogida",
                 response_model=RespuestaReserva, response_model_exclude_none=True)
    def recoger(reservaId: str, entrada: RegistrarRecogida, actor: Actor = actor_dep,
                clave: str = clave_dep):
        return ejecutar(servicio.recoger, actor, clave, reservaId, entrada.codigo,
                        entrada.cantidadEntregada, entrada.condicionesConfirmadas)

    @router.post("/{reservaId}/confirmaciones", operation_id="confirmarRecepcion",
                 response_model=RespuestaReserva, response_model_exclude_none=True)
    def confirmar(reservaId: str, entrada: ConfirmarRecepcion, actor: Actor = actor_dep,
                  clave: str = clave_dep):
        novedad = (entrada.novedad.tipo, entrada.novedad.descripcion) if entrada.novedad else None
        return ejecutar(servicio.confirmar, actor, clave, reservaId, entrada.cantidadRecibida,
                        entrada.costoTransporte, entrada.versionAvisoAceptada, novedad)

    return router
