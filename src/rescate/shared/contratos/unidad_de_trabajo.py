"""Puerto UnidadDeTrabajo: una transacción por caso de uso, con sus eventos en el outbox.

Vive en `contratos/` y no importa frameworks para que `application/` y los contratos de
frontera puedan depender de él sin cargar SQLAlchemy (ADR-001). Las implementaciones,
SQL y en memoria, están en `shared/uow.py`.

El tipo de `conexion` es la `Connection` de SQLAlchemy solo para el verificador de tipos
(`TYPE_CHECKING`): en ejecución no se importa. Es la excepción aceptada en ADR-001, porque
los adaptadores de persistencia necesitan la conexión de la transacción compartida.
"""

from collections.abc import Callable
from types import TracebackType
from typing import TYPE_CHECKING, Protocol, Self

from rescate.shared.eventos import EventoDominio

if TYPE_CHECKING:
    from sqlalchemy import Connection


class UnidadDeTrabajo(Protocol):
    def __enter__(self) -> Self: ...
    def __exit__(
        self,
        tipo: type[BaseException] | None,
        error: BaseException | None,
        traza: TracebackType | None,
    ) -> None: ...

    @property
    def conexion(self) -> "Connection":
        """Conexión transaccional; solo existe en la implementación SQL."""
        ...

    def registrar_evento(self, evento: EventoDominio) -> None: ...

    def al_revertir(self, accion: Callable[[], None]) -> None:
        """Acción que se ejecuta si la transacción se revierte. La usan los adaptadores en
        memoria (p. ej. los fakes) para deshacer su estado; lo de PostgreSQL lo deshace el
        rollback."""
        ...


FabricaUnidadDeTrabajo = Callable[[], UnidadDeTrabajo]
