"""ADR-001: domain/ y application/ no cargan frameworks, ni directa ni indirectamente.

Lo que pueden importar de shared/ (contratos, errores, eventos) tampoco debe cargarlos.
Se comprueba en un proceso aparte, porque en el de pytest los frameworks ya están cargados.
"""

import subprocess
import sys

MODULOS_PERMITIDOS = [
    "rescate.shared.contratos.autorizacion",
    "rescate.shared.contratos.eventos",
    "rescate.shared.contratos.inventario",
    "rescate.shared.contratos.unidad_de_trabajo",
    "rescate.shared.errores",
    "rescate.shared.eventos",
    # domain/ y application/ de los contextos (ADR-001 reglas 1 y 2)
    "rescate.compliance_traceability.domain.auditoria",
    "rescate.compliance_traceability.domain.prevalidacion",
    "rescate.compliance_traceability.domain.reglas",
    "rescate.compliance_traceability.application.puertos",
    "rescate.compliance_traceability.application.auditoria",
    "rescate.compliance_traceability.application.prevalidacion",
]
FRAMEWORKS = ["sqlalchemy", "fastapi", "starlette", "pydantic", "psycopg", "google.genai"]


def test_contratos_de_shared_no_cargan_frameworks():
    codigo = (
        "import importlib, sys\n"
        f"for m in {MODULOS_PERMITIDOS!r}: importlib.import_module(m)\n"
        f"print(','.join(f for f in {FRAMEWORKS!r} if f in sys.modules))\n"
    )
    salida = subprocess.run(
        [sys.executable, "-c", codigo], capture_output=True, text=True, check=True
    ).stdout.strip()
    assert salida == "", f"Frameworks cargados por los contratos: {salida}"
