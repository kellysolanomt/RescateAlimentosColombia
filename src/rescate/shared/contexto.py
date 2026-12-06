"""Contexto de la petición en curso: el request_id viaja a logs, errores y eventos."""

import re
from contextvars import ContextVar, Token
from uuid import uuid4

_request_id: ContextVar[str | None] = ContextVar("request_id", default=None)
_FORMATO_VALIDO = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def request_id_actual() -> str | None:
    return _request_id.get()


def nuevo_request_id(propuesto: str | None = None) -> str:
    """Acepta el request_id del cliente solo si es corto y seguro para logs."""
    if propuesto and _FORMATO_VALIDO.match(propuesto):
        return propuesto
    return uuid4().hex


def fijar_request_id(valor: str | None) -> Token:
    return _request_id.set(valor)


def restablecer_request_id(token: Token) -> None:
    _request_id.reset(token)
