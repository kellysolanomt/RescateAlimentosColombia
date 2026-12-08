"""Lote (raíz transaccional) y Asignacion (domain.md §3.1 y §3.4; data-model.md «Lote»).

Los objetos son inmutables: cada transición devuelve un lote nuevo. La aplicación valida
antes de llamar (para lanzar los errores del contrato `GestionInventario`); aquí las
transiciones solo protegen las invariantes con `ValueError`, que sería un error de
programación.
"""

from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from enum import StrEnum

from rescate.donations_inventory.domain.categorias import CODIGOS
from rescate.donations_inventory.domain.tiempo import limite_utc

UNIDADES = frozenset({"unidad", "kg", "litro", "paquete"})
TIPOS_FECHA = frozenset({"vencimiento", "duracionMinima", "estimada"})
TIPOS_ALERTABLES = frozenset({"vencimiento", "duracionMinima"})  # I-LOT-10
UMBRAL_ALERTA = timedelta(days=5)
CERO = Decimal(0)


class EstadoLote(StrEnum):
    BORRADOR = "Borrador"
    PUBLICADO = "Publicado"
    AGOTADO = "Agotado"


class EstadoAsignacion(StrEnum):
    COMPROMETIDA = "Comprometida"
    LIBERADA = "Liberada"
    CONSUMIDA = "Consumida"


@dataclass(frozen=True)
class VentanaRecogida:
    inicio: datetime
    fin: datetime

    def valida(self, plazo: datetime) -> bool:
        return self.inicio < self.fin <= plazo  # I-LOT-4: no se recorta


@dataclass(frozen=True)
class Declaracion:
    aceptada_por: str
    aceptada_en: datetime


@dataclass(frozen=True)
class DatosLote:
    """Lo que el donante envía por cada lote al publicar."""

    alimento: str
    categoria: str
    cantidad: Decimal
    unidad: str
    peso_unitario_kg: Decimal
    fecha_limite: date
    tipo_fecha: str
    plazo_aprovechamiento: datetime
    ventana: VentanaRecogida
    conservacion: str
    declaracion_aptitud: bool


def _utc(instante: datetime) -> datetime:
    return instante.astimezone(UTC)


def motivos_de_rechazo(datos: DatosLote, ahora: datetime) -> tuple[str, ...]:
    """Invariantes de publicación (T1). Un lote con motivos queda en Borrador (T1′)."""
    limite = limite_utc(datos.fecha_limite)
    motivos = []
    if ahora >= limite:
        motivos.append("fecha_limite_vencida")  # I-LOT-1
    if datos.categoria not in CODIGOS:
        motivos.append("categoria_no_admitida")  # I-LOT-2
    if datos.plazo_aprovechamiento > limite:
        motivos.append("plazo_posterior_a_fecha_limite")  # I-LOT-3
    if datos.plazo_aprovechamiento <= ahora:
        motivos.append("plazo_vencido")  # I-LOT-3 (PL-DON-19)
    if not datos.ventana.valida(datos.plazo_aprovechamiento):
        motivos.append("ventana_invalida")  # I-LOT-4
    if datos.unidad not in UNIDADES:
        motivos.append("unidad_no_admitida")
    if datos.cantidad <= 0 or datos.peso_unitario_kg <= 0:
        motivos.append("cantidad_invalida")
    if not datos.declaracion_aptitud:
        motivos.append("declaracion_requerida")  # I-LOT-11
    return tuple(motivos)


@dataclass(frozen=True)
class Lote:
    id: str
    donacion_id: str
    donante_id: str
    municipio: str
    alimento: str
    categoria: str
    cantidad_total: Decimal
    unidad: str
    peso_unitario_kg: Decimal
    fecha_limite: date
    tipo_fecha: str
    limite_utc: datetime
    plazo_aprovechamiento: datetime
    ventana: VentanaRecogida
    conservacion: str
    declaracion: Declaracion | None
    estado: EstadoLote
    creado_en: datetime
    publicado_en: datetime | None = None
    motivos: tuple[str, ...] = ()
    comprometida: Decimal = CERO
    consumida: Decimal = CERO
    no_aprovechada: Decimal = CERO
    faltante: Decimal = CERO
    alertado: bool = False
    recordado: bool = False

    @property
    def disponible(self) -> Decimal:
        """I-LOT-5. En PostgreSQL es una columna generada con CHECK."""
        return (
            self.cantidad_total
            - self.comprometida
            - self.consumida
            - self.no_aprovechada
            - self.faltante
        )

    def vigente(self, ahora: datetime) -> bool:
        """Por la hora, nunca solo por el estado guardado (FR-005)."""
        return (
            self.estado in (EstadoLote.PUBLICADO, EstadoLote.AGOTADO)
            and ahora < self.plazo_aprovechamiento
            and ahora < self.limite_utc
        )

    def elegible(self, ahora: datetime) -> bool:
        return self.vigente(ahora) and self.estado is EstadoLote.PUBLICADO

    def comprometer(self, cantidad: Decimal) -> "Lote":
        """T3, o T2 si el disponible queda en 0."""
        if not CERO < cantidad <= self.disponible:
            raise ValueError("compromiso fuera del disponible")
        nuevo = replace(self, comprometida=self.comprometida + cantidad)
        return replace(nuevo, estado=EstadoLote.AGOTADO if nuevo.disponible == 0 else self.estado)

    def liberar(self, cantidad: Decimal, ahora: datetime) -> tuple["Lote", bool]:
        """T4 si el lote es vigente; si no (T8/T12 por la hora), pasa a no aprovechada."""
        if not CERO < cantidad <= self.comprometida:
            raise ValueError("liberación mayor que lo comprometido")
        if self.vigente(ahora):
            return (
                replace(
                    self, comprometida=self.comprometida - cantidad, estado=EstadoLote.PUBLICADO
                ),
                True,
            )
        return (
            replace(
                self,
                comprometida=self.comprometida - cantidad,
                no_aprovechada=self.no_aprovechada + cantidad,
            ),
            False,
        )

    def consumir(self, comprometida: Decimal, entregada: Decimal) -> "Lote":
        """Recogida: el faltante no vuelve al disponible (I-LOT-9)."""
        if not CERO < entregada <= comprometida <= self.comprometida:
            raise ValueError("consumo fuera de lo comprometido")
        return replace(
            self,
            comprometida=self.comprometida - comprometida,
            consumida=self.consumida + entregada,
            faltante=self.faltante + comprometida - entregada,
        )

    def requiere_alerta(self, ahora: datetime) -> bool:
        """Regla de I-LOT-10 «alertar» (research R8); `estimada` nunca se alerta."""
        return (
            not self.alertado
            and self.elegible(ahora)
            and self.tipo_fecha in TIPOS_ALERTABLES
            and self.disponible > 0
            and self.limite_utc - ahora < UMBRAL_ALERTA
        )

    def marcar_alertado(self) -> "Lote":
        return replace(self, alertado=True)


def crear_lote(
    datos: DatosLote,
    *,
    lote_id: str,
    donacion_id: str,
    donante_id: str,
    municipio: str,
    ahora: datetime,
    declarante: str,
) -> Lote:
    """Publica el lote si cumple las invariantes (T1); si no, queda en Borrador (T1′)."""
    motivos = motivos_de_rechazo(datos, ahora)
    publicado = not motivos
    return Lote(
        id=lote_id,
        donacion_id=donacion_id,
        donante_id=donante_id,
        municipio=municipio,
        alimento=datos.alimento,
        categoria=datos.categoria,
        cantidad_total=datos.cantidad,
        unidad=datos.unidad,
        peso_unitario_kg=datos.peso_unitario_kg,
        fecha_limite=datos.fecha_limite,
        tipo_fecha=datos.tipo_fecha,
        limite_utc=limite_utc(datos.fecha_limite),
        plazo_aprovechamiento=_utc(datos.plazo_aprovechamiento),
        ventana=VentanaRecogida(_utc(datos.ventana.inicio), _utc(datos.ventana.fin)),
        conservacion=datos.conservacion,
        declaracion=Declaracion(declarante, ahora) if datos.declaracion_aptitud else None,
        estado=EstadoLote.PUBLICADO if publicado else EstadoLote.BORRADOR,
        creado_en=ahora,
        publicado_en=ahora if publicado else None,
        motivos=motivos,
    )


@dataclass(frozen=True)
class Asignacion:
    id: str
    lote_id: str
    reserva_id: str
    clave_idempotencia: str
    cantidad: Decimal
    estado: EstadoAsignacion
    creada_en: datetime
    cantidad_entregada: Decimal | None = None  # solo si Consumida
    cantidad_faltante: Decimal | None = None  # solo si Consumida
    volvio_al_disponible: bool | None = None  # solo si Liberada
    cerrada_en: datetime | None = field(default=None)

    @classmethod
    def nueva(
        cls,
        asignacion_id: str,
        lote_id: str,
        reserva_id: str,
        clave: str,
        cantidad: Decimal,
        ahora: datetime,
    ) -> "Asignacion":
        return cls(
            asignacion_id,
            lote_id,
            reserva_id,
            clave,
            cantidad,
            EstadoAsignacion.COMPROMETIDA,
            ahora,
        )

    def es_reintento(self, lote_id: str, cantidad: Decimal) -> bool:
        """Misma reserva y clave: es reintento solo con el mismo lote y cantidad (I-LOT-7)."""
        return self.lote_id == lote_id and self.cantidad == cantidad

    def liberar(self, volvio_al_disponible: bool, ahora: datetime) -> "Asignacion":
        return replace(
            self,
            estado=EstadoAsignacion.LIBERADA,
            volvio_al_disponible=volvio_al_disponible,
            cerrada_en=ahora,
        )

    def consumir(self, entregada: Decimal, ahora: datetime) -> "Asignacion":
        return replace(
            self,
            estado=EstadoAsignacion.CONSUMIDA,
            cantidad_entregada=entregada,
            cantidad_faltante=self.cantidad - entregada,
            cerrada_en=ahora,
        )
