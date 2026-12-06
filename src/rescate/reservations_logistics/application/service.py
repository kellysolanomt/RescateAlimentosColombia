"""Casos de uso RES. La unidad de trabajo aportada por el adaptador es atómica."""
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal
from hmac import compare_digest
from typing import Callable, ContextManager, Protocol
from uuid import uuid4


class ErrorReserva(ValueError):
    """Error de negocio que la interfaz HTTP debe traducir."""


@dataclass(frozen=True)
class Actor:
    usuario: str
    organizacion: str


@dataclass(frozen=True)
class Asignacion:
    id: str
    donante: str
    unidad: str
    inicio: datetime
    fin: datetime
    aprovechamiento: datetime


@dataclass(frozen=True)
class Reserva:
    id: str
    lote: str
    receptora: str
    asignacion: Asignacion
    cantidad: Decimal
    vence: datetime
    codigo: str | None
    estado: str = "activa"
    entregada: Decimal | None = None
    recibida: Decimal | None = None


class Transaccion(Protocol):
    """Bloquea las lecturas de escritura hasta salir del contexto transaccional."""

    def leer_reserva(self, reserva_id: str) -> Reserva: ...
    def guardar(self, reserva: Reserva) -> None: ...
    def leer_reintento(self, alcance: tuple[str, str, str]) -> tuple | None: ...
    def guardar_reintento(self, alcance: tuple[str, str, str], solicitud: tuple,
                          resultado: Reserva) -> None: ...
    def comprometer(self, lote: str, reserva_id: str, cantidad: Decimal,
                     clave: str) -> Asignacion: ...
    def liberar(self, asignacion_id: str) -> None: ...
    def consumir(self, asignacion_id: str, entregada: Decimal) -> None: ...
    def emitir(self, evento: dict) -> None: ...


def _cantidad(valor: Decimal, minimo: Decimal, maximo: Decimal | None = None):
    if not valor.is_finite() or valor < minimo or (maximo is not None and valor > maximo):
        raise ErrorReserva("cantidad_invalida")


class ServicioReservas:
    def __init__(self, transaccion: Callable[[], ContextManager[Transaccion]],
                 autorizado: Callable[[Actor, str], bool], reloj: Callable[[], datetime],
                 emitir_codigo: Callable[[], str], duracion: timedelta,
                 version_aviso: Callable[[], str]):
        if duracion <= timedelta(0):
            raise ValueError("La duración debe ser positiva")
        self.transaccion = transaccion
        self.autorizado = autorizado
        self.reloj = reloj
        self.emitir_codigo = emitir_codigo
        self.duracion = duracion
        self.version_aviso = version_aviso

    def _operar(self, actor, operacion, clave, solicitud, cambio):
        if not clave or not self.autorizado(actor, operacion):
            raise ErrorReserva("clave_invalida" if not clave else "actor_no_habilitado")
        alcance = (actor.organizacion, operacion, clave)
        with self.transaccion() as tx:
            previo = tx.leer_reintento(alcance)
            if previo is not None:
                if previo[0] != solicitud:
                    raise ErrorReserva("conflicto_idempotencia")
                return previo[1]
            resultado = cambio(tx, self.reloj())
            tx.guardar_reintento(alcance, solicitud, resultado)
            return resultado

    @staticmethod
    def _registrar(tx, reserva, actor, ahora, tipo, **datos):
        tx.guardar(reserva)
        tx.emitir({
            "idEvento": str(uuid4()), "tipo": tipo, "ocurridoEn": ahora.isoformat(),
            "reservaId": reserva.id, "loteId": reserva.lote,
            "donanteId": reserva.asignacion.donante, "receptoraId": reserva.receptora,
            "actorId": actor.usuario if actor else None,
            "unidad": reserva.asignacion.unidad, "cantidadReservada": reserva.cantidad,
            **datos,
        })
        return reserva

    @staticmethod
    def _vigente(reserva, ahora):
        if reserva.estado != "activa" or ahora >= reserva.vence:
            raise ErrorReserva("reserva_no_activa")

    @staticmethod
    def _titular(actor, organizacion):
        if actor.organizacion != organizacion:
            raise ErrorReserva("actor_no_titular")

    def crear(self, actor: Actor, clave: str, lote: str, cantidad: Decimal):
        _cantidad(cantidad, Decimal(0))
        if not lote or cantidad == 0:
            raise ErrorReserva("reserva_invalida")

        def cambio(tx, ahora):
            reserva_id = str(uuid4())
            asignacion = tx.comprometer(lote, reserva_id, cantidad, clave)
            vence = min(ahora + self.duracion, asignacion.fin, asignacion.aprovechamiento)
            if vence <= ahora:
                raise ErrorReserva("lote_fuera_de_plazo")
            codigo = self.emitir_codigo()
            if not codigo:
                raise ErrorReserva("codigo_no_disponible")
            reserva = Reserva(reserva_id, lote, actor.organizacion, asignacion,
                              cantidad, vence, codigo)
            return self._registrar(tx, reserva, actor, ahora, "ReservaCreada")

        return self._operar(actor, "crear", clave, (lote, cantidad), cambio)

    def cancelar(self, actor: Actor, clave: str, reserva_id: str):
        def cambio(tx, ahora):
            reserva = tx.leer_reserva(reserva_id)
            self._titular(actor, reserva.receptora)
            self._vigente(reserva, ahora)
            tx.liberar(reserva.asignacion.id)
            return self._registrar(tx, replace(reserva, estado="cancelada", codigo=None),
                                   actor, ahora, "ReservaCancelada")

        return self._operar(actor, "cancelar", clave, (reserva_id,), cambio)

    def expirar(self, reserva_id: str):
        with self.transaccion() as tx:
            reserva = tx.leer_reserva(reserva_id)
            ahora = self.reloj()
            if reserva.estado != "activa" or ahora < reserva.vence:
                return reserva
            tx.liberar(reserva.asignacion.id)
            return self._registrar(tx, replace(reserva, estado="expirada", codigo=None),
                                   None, ahora, "ReservaExpirada")

    def expirar_lote(
        self, buscar_vencidas: Callable[[datetime, int], list[str]], limite: int = 100,
    ) -> list[Reserva]:
        """Procesa candidatas de una consulta acotada; expirar verifica cada estado."""
        if limite < 1:
            raise ValueError("El límite debe ser positivo")
        candidatas = buscar_vencidas(self.reloj(), limite)
        return [self.expirar(reserva_id) for reserva_id in candidatas[:limite]]

    def recoger(self, actor: Actor, clave: str, reserva_id: str, codigo: str,
                entregada: Decimal, condiciones_confirmadas: bool):
        def cambio(tx, ahora):
            reserva = tx.leer_reserva(reserva_id)
            self._titular(actor, reserva.asignacion.donante)
            self._vigente(reserva, ahora)
            if not reserva.asignacion.inicio <= ahora < reserva.asignacion.fin:
                raise ErrorReserva("fuera_de_ventana")
            if not condiciones_confirmadas or reserva.codigo is None or not compare_digest(
                    codigo.encode(), reserva.codigo.encode()):
                raise ErrorReserva("recogida_invalida")
            _cantidad(entregada, Decimal(0), reserva.cantidad)
            if entregada == 0:
                raise ErrorReserva("cantidad_invalida")
            tx.consumir(reserva.asignacion.id, entregada)
            return self._registrar(
                tx, replace(reserva, estado="recogida", codigo=None, entregada=entregada),
                actor, ahora, "RecogidaRegistrada", cantidadEntregada=entregada,
                cantidadFaltante=reserva.cantidad - entregada,
            )

        from hashlib import sha256
        huella_codigo = sha256(codigo.encode()).hexdigest()
        return self._operar(actor, "recoger", clave,
                            (reserva_id, huella_codigo, entregada, condiciones_confirmadas), cambio)

    def confirmar(self, actor: Actor, clave: str, reserva_id: str, recibida: Decimal,
                  costo: Decimal, version: str, novedad: tuple[str, str] | None = None):
        def cambio(tx, ahora):
            reserva = tx.leer_reserva(reserva_id)
            self._titular(actor, reserva.receptora)
            if reserva.estado != "recogida":
                raise ErrorReserva("recogida_requerida")
            _cantidad(recibida, Decimal(0), reserva.entregada)
            _cantidad(costo, Decimal(0))
            if not version or version != self.version_aviso():
                raise ErrorReserva("aviso_no_aceptado")
            if (novedad is None and recibida != reserva.entregada) or (
                    novedad is not None and not all(parte.strip() for parte in novedad)):
                raise ErrorReserva("novedad_requerida")
            return self._registrar(
                tx, replace(reserva, estado="cerrada", recibida=recibida),
                actor, ahora, "RecepcionConfirmada", cantidadEntregada=reserva.entregada,
                cantidadRecibida=recibida, costoTransporte=costo,
                avisoResponsabilidad={"version": version, "actorId": actor.usuario,
                                      "aceptadoEn": ahora.isoformat()},
                novedades=[{"tipo": novedad[0], "descripcion": novedad[1]}] if novedad else [],
            )

        return self._operar(actor, "confirmar", clave,
                            (reserva_id, recibida, costo, version, novedad), cambio)
