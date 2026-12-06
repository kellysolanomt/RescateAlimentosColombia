"""Logs estructurados en JSON con el request_id de cada petición (ADR-007).

Uso en cualquier capa:

    log = logging.getLogger(__name__)
    log.info("reserva_creada", extra={"reservaId": reserva.id, "loteId": lote})

El mensaje es un nombre de suceso corto; los datos van en `extra`. Nunca registrar
contraseñas, tokens ni códigos de recogida.
"""

import json
import logging
import sys
from datetime import UTC, datetime

from rescate.shared.contexto import request_id_actual

_ATRIBUTOS_ESTANDAR = set(logging.LogRecord("", 0, "", 0, "", (), None).__dict__) | {
    "message",
    "asctime",
    "request_id",
}

_fabrica_original = logging.getLogRecordFactory()


def _fabrica_con_contexto(*args, **kwargs) -> logging.LogRecord:
    registro = _fabrica_original(*args, **kwargs)
    registro.request_id = request_id_actual()
    return registro


class FormatoJson(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        datos = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "nivel": record.levelname,
            "logger": record.name,
            "mensaje": record.getMessage(),
            "requestId": getattr(record, "request_id", None),
        }
        for clave, valor in record.__dict__.items():
            if clave not in _ATRIBUTOS_ESTANDAR and not clave.startswith("_"):
                datos[clave] = valor
        if record.exc_info:
            datos["excepcion"] = self.formatException(record.exc_info)
        return json.dumps(datos, ensure_ascii=False, default=str)


def configurar_logs(nivel: str = "INFO") -> None:
    """Idempotente: se puede llamar varias veces (pruebas, recargas)."""
    logging.setLogRecordFactory(_fabrica_con_contexto)
    manejador = logging.StreamHandler(sys.stdout)
    manejador.setFormatter(FormatoJson())
    raiz = logging.getLogger()
    raiz.handlers = [h for h in raiz.handlers if not getattr(h, "_rescate", False)]
    manejador._rescate = True  # type: ignore[attr-defined]
    raiz.addHandler(manejador)
    raiz.setLevel(nivel.upper())
    # El middleware registra cada petición con su request_id; el log de acceso de uvicorn sobra.
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
