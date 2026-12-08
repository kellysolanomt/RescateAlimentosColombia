"""Errores propios de DON.

`ClaveIdempotenciaReutilizada` es el sustituto local del PR-1 a `shared/` (research R7):
tiene el mismo código y la misma categoría (409) que tendrá en
`shared/contratos/inventario.py`. Cuando el PR-1 se fusione, se importa de allí y se borra
esta clase.
"""

from rescate.shared.errores import Conflicto


class ClaveIdempotenciaReutilizada(Conflicto):
    """La misma clave se usó para la misma operación con otro contenido (I-LOT-7)."""

    def __init__(self, **detalles: str):
        super().__init__(
            "clave_idempotencia_reutilizada",
            "La clave de idempotencia ya se usó con otro contenido",
            **detalles,
        )
