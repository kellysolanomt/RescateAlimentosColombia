"""Dobles en memoria de los contratos de frontera, para trabajar en paralelo (Fase 1).

Cada contexto prueba contra estos fakes; en la Fase 2 su dueño los reemplaza por el
adaptador real desde `rescate.<contexto>.composicion.proveer` (ver main.py). Se
comportan como dice el contrato, incluidos errores y reversión, para que las pruebas
contra ellos signifiquen algo.
"""

import threading
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

from fastapi import Header

from rescate.shared.contratos.autorizacion import (
    Accion,
    Actor,
    DecisionAutorizacion,
    Motivo,
    Perfil,
    Resultado,
)
from rescate.shared.contratos.inventario import (
    Asignacion,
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
from rescate.shared.errores import DatosInvalidos, NoAutenticado
from rescate.shared.eventos import EventoDominio

Reloj = Callable[[], datetime]


def reloj_utc() -> datetime:
    return datetime.now(UTC)


# --- Autorización (IAM) -------------------------------------------------------------

_PERFIL_REQUERIDO = {
    Accion.PUBLICAR: Perfil.DONANTE,
    Accion.REGISTRAR_RECOGIDA: Perfil.DONANTE,
    Accion.RESERVAR: Perfil.RECEPTORA,
    Accion.CONFIRMAR_RECEPCION: Perfil.RECEPTORA,
    Accion.ADMINISTRAR: Perfil.ADMINISTRADOR,
}


@dataclass
class OrganizacionFake:
    perfil: Perfil
    estado: str = "VERIFICADA"  # PENDIENTE | VERIFICADA | SUSPENDIDA | RECHAZADA


class AutorizacionFake:
    """Sin organizaciones registradas confía en el perfil del actor y la da por verificada
    (modo local). Con organizaciones, aplica la matriz de §6 de IAM."""

    def __init__(
        self,
        organizaciones: dict[str, OrganizacionFake] | None = None,
        reloj: Reloj = reloj_utc,
    ):
        self.organizaciones = organizaciones
        self.disponible = True  # False simula IAM caído -> NO_DISPONIBLE
        self._reloj = reloj

    def autorizar(
        self,
        actor: Actor,
        accion: Accion,
        referencia: str | None = None,
        *,
        receptora_id: str | None = None,
    ) -> DecisionAutorizacion:
        def decision(resultado: Resultado, motivo: Motivo | None = None, estado=None):
            return DecisionAutorizacion(
                resultado,
                accion,
                actor.usuario_id,
                actor.organizacion_id,
                self._reloj(),
                motivo,
                estado,
                1,
            )

        if not self.disponible:
            return decision(Resultado.NO_DISPONIBLE)
        if self.organizaciones is None:
            org = OrganizacionFake(actor.perfil)
        elif actor.organizacion_id not in self.organizaciones:
            return decision(Resultado.DENEGADO, Motivo.SIN_MEMBRESIA)
        else:
            org = self.organizaciones[actor.organizacion_id]
        if org.perfil != _PERFIL_REQUERIDO[accion]:
            return decision(Resultado.DENEGADO, Motivo.PERFIL_INCOMPATIBLE, org.estado)
        estados = (
            {"VERIFICADA", "SUSPENDIDA"} if accion is Accion.CONFIRMAR_RECEPCION else {"VERIFICADA"}
        )
        if accion is not Accion.ADMINISTRAR and org.estado not in estados:
            return decision(Resultado.DENEGADO, Motivo.ORGANIZACION_NO_VERIFICADA, org.estado)
        # El modo local sin catálogo continúa siendo deliberadamente permisivo.
        # Con catálogo explícito, aplicar el mismo dato obligatorio que IAM real.
        if accion is Accion.REGISTRAR_RECOGIDA and self.organizaciones is not None:
            if not receptora_id:
                return decision(Resultado.NO_DISPONIBLE, estado=org.estado)
            receptora = self.organizaciones.get(receptora_id)
            if receptora is None or receptora.perfil is not Perfil.RECEPTORA:
                return decision(Resultado.DENEGADO, Motivo.PERFIL_INCOMPATIBLE, org.estado)
            if receptora.estado != "VERIFICADA":
                return decision(Resultado.DENEGADO, Motivo.ORGANIZACION_NO_VERIFICADA, org.estado)
        return decision(Resultado.PERMITIDO, estado=org.estado)


def actor_desde_cabeceras(
    x_actor_usuario: str | None = Header(default=None),
    x_actor_organizacion: str | None = Header(default=None),
    x_actor_perfil: str | None = Header(default=None),
) -> Actor:
    """Solo para AUTENTICACION=fake: el actor viene en cabeceras X-Actor-*."""
    if not (x_actor_usuario and x_actor_organizacion and x_actor_perfil):
        raise NoAutenticado(
            "actor_requerido",
            "Modo fake: envíe X-Actor-Usuario, X-Actor-Organizacion y X-Actor-Perfil",
        )
    try:
        perfil = Perfil(x_actor_perfil.upper())
    except ValueError as error:
        raise DatosInvalidos("perfil_invalido", "Perfil desconocido") from error
    return Actor(x_actor_usuario, x_actor_organizacion, perfil)


# --- Inventario (DON) ---------------------------------------------------------------


@dataclass(frozen=True)
class LoteFake:
    lote_id: str
    donante_id: str
    unidad: str
    disponible: Decimal
    inicio_recogida: datetime
    fin_recogida: datetime
    plazo_aprovechamiento: datetime
    fecha_limite: datetime
    estado: str = "Publicado"  # Publicado | Agotado | Cerrado | Vencido | Retirado
    faltante: Decimal = Decimal(0)


@dataclass(frozen=True)
class _AsignacionFake:
    asignacion: Asignacion
    clave: str
    estado: str = "Comprometida"  # Comprometida | Liberada | Consumida


class InventarioFake:
    """Implementa GestionInventario en memoria, con reversión por la unidad de trabajo."""

    def __init__(self, reloj: Reloj = reloj_utc):
        self._reloj = reloj
        self._candado = threading.RLock()
        self.lotes: dict[str, LoteFake] = {}
        self.asignaciones: dict[str, _AsignacionFake] = {}

    def agregar_lote(
        self,
        lote_id: str,
        cantidad: Decimal,
        donante_id: str = "org-donante-demo",
        unidad: str = "unidad",
        horas_ventana: int = 48,
    ) -> LoteFake:
        ahora = self._reloj()
        lote = LoteFake(
            lote_id,
            donante_id,
            unidad,
            Decimal(cantidad),
            ahora,
            ahora + timedelta(hours=horas_ventana),
            ahora + timedelta(hours=horas_ventana),
            ahora + timedelta(hours=horas_ventana + 24),
        )
        self.lotes[lote_id] = lote
        return lote

    def _guardar_lote(self, uow: UnidadDeTrabajo, nuevo: LoteFake) -> None:
        anterior = self.lotes[nuevo.lote_id]
        self.lotes[nuevo.lote_id] = nuevo
        uow.al_revertir(lambda: self.lotes.__setitem__(nuevo.lote_id, anterior))

    def _guardar_asignacion(self, uow: UnidadDeTrabajo, nueva: _AsignacionFake) -> None:
        clave = nueva.asignacion.asignacion_id
        anterior = self.asignaciones.get(clave)

        def deshacer() -> None:
            if anterior is None:
                self.asignaciones.pop(clave, None)
            else:
                self.asignaciones[clave] = anterior

        self.asignaciones[clave] = nueva
        uow.al_revertir(deshacer)

    def _vigente(self, lote: LoteFake) -> bool:
        ahora = self._reloj()
        return (
            lote.estado in {"Publicado", "Agotado"}
            and ahora < lote.plazo_aprovechamiento
            and ahora < lote.fecha_limite
        )

    def _evento(self, uow: UnidadDeTrabajo, tipo: str, lote: LoteFake, **datos) -> None:
        uow.registrar_evento(
            EventoDominio(tipo, "DON", lote.lote_id, {"loteId": lote.lote_id, **datos})
        )

    def comprometer(
        self,
        uow: UnidadDeTrabajo,
        lote_id: str,
        reserva_id: str,
        cantidad: Decimal,
        clave_idempotencia: str,
    ) -> Asignacion:
        with self._candado:
            for existente in self.asignaciones.values():
                if (existente.clave, existente.asignacion.reserva_id) == (
                    clave_idempotencia,
                    reserva_id,
                ):
                    return existente.asignacion
            lote = self.lotes.get(lote_id)
            if lote is None:
                raise LoteNoEncontrado(lote_id)
            if lote.estado != "Publicado" or not self._vigente(lote):
                raise LoteNoElegible(lote_id)
            if cantidad <= 0:
                raise DatosInvalidos("cantidad_invalida")
            if cantidad > lote.disponible:
                raise InventarioInsuficiente(lote_id, lote.disponible)
            restante = lote.disponible - cantidad
            self._guardar_lote(
                uow,
                replace(
                    lote, disponible=restante, estado="Agotado" if restante == 0 else "Publicado"
                ),
            )
            asignacion = Asignacion(
                str(uuid4()),
                lote_id,
                reserva_id,
                lote.donante_id,
                cantidad,
                lote.unidad,
                lote.inicio_recogida,
                lote.fin_recogida,
                lote.plazo_aprovechamiento,
            )
            self._guardar_asignacion(uow, _AsignacionFake(asignacion, clave_idempotencia))
            self._evento(
                uow,
                "InventarioComprometido",
                lote,
                asignacionId=asignacion.asignacion_id,
                reservaId=reserva_id,
                cantidad=cantidad,
                unidad=lote.unidad,
                disponibleRestante=restante,
            )
            return asignacion

    def _comprometida(self, asignacion_id: str) -> _AsignacionFake:
        registro = self.asignaciones.get(asignacion_id)
        if registro is None:
            raise AsignacionNoEncontrada(asignacion_id)
        if registro.estado != "Comprometida":
            raise AsignacionNoComprometida(asignacion_id)
        return registro

    def liberar(self, uow: UnidadDeTrabajo, asignacion_id: str) -> ResultadoLiberacion:
        with self._candado:
            registro = self._comprometida(asignacion_id)
            a = registro.asignacion
            lote = self.lotes[a.lote_id]
            vuelve = self._vigente(lote)
            if vuelve:
                self._guardar_lote(
                    uow,
                    replace(lote, disponible=lote.disponible + a.cantidad, estado="Publicado"),
                )
            self._guardar_asignacion(uow, replace(registro, estado="Liberada"))
            self._evento(
                uow,
                "InventarioLiberado",
                lote,
                asignacionId=asignacion_id,
                reservaId=a.reserva_id,
                cantidad=a.cantidad,
                unidad=a.unidad,
                volvioAlDisponible=vuelve,
            )
            return ResultadoLiberacion(asignacion_id, a.cantidad, vuelve)

    def consumir(
        self, uow: UnidadDeTrabajo, asignacion_id: str, cantidad_entregada: Decimal
    ) -> ResultadoConsumo:
        with self._candado:
            registro = self._comprometida(asignacion_id)
            a = registro.asignacion
            lote = self.lotes[a.lote_id]
            if not self._vigente(lote):
                raise LoteNoVigente(a.lote_id)
            if not Decimal(0) < cantidad_entregada <= a.cantidad:
                raise DatosInvalidos("cantidad_invalida")
            faltante = a.cantidad - cantidad_entregada
            self._guardar_lote(uow, replace(lote, faltante=lote.faltante + faltante))
            self._guardar_asignacion(uow, replace(registro, estado="Consumida"))
            self._evento(
                uow,
                "InventarioConsumido",
                lote,
                asignacionId=asignacion_id,
                reservaId=a.reserva_id,
                cantidadEntregada=cantidad_entregada,
                cantidadFaltante=faltante,
                unidad=a.unidad,
            )
            return ResultadoConsumo(asignacion_id, cantidad_entregada, faltante)
