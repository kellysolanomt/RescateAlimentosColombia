"""Errores de negocio comunes. El dominio y la aplicación los lanzan; solo la capa HTTP
(`shared.api`) los traduce a estados HTTP. Así el dominio no depende de FastAPI.

Cada error lleva un `codigo` estable en snake_case (p. ej. "inventario_insuficiente"),
que es lo que reciben los clientes y lo que verifican las pruebas.
"""

from typing import Any


class ErrorNegocio(Exception):
    """Base. Usar una subclase para indicar la categoría del error."""

    def __init__(self, codigo: str, mensaje: str | None = None, **detalles: Any):
        super().__init__(mensaje or codigo)
        self.codigo = codigo
        self.mensaje = mensaje or codigo
        self.detalles = detalles


class DatosInvalidos(ErrorNegocio):
    """La solicitud viola una regla de validación (HTTP 422)."""


class NoAutenticado(ErrorNegocio):
    """No hay un actor identificado (HTTP 401)."""


class NoAutorizado(ErrorNegocio):
    """El actor no puede realizar la operación (HTTP 403)."""


class NoEncontrado(ErrorNegocio):
    """El recurso no existe o no es visible para el actor (HTTP 404)."""


class Conflicto(ErrorNegocio):
    """La operación choca con el estado actual: saldo, estado, idempotencia (HTTP 409)."""


class NoDisponible(ErrorNegocio):
    """Una dependencia no responde; la operación no se ejecutó y puede reintentarse (HTTP 503)."""
