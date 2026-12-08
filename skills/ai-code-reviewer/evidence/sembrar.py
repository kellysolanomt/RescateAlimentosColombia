"""Siembra en una copia de trabajo un defecto por comprobación y controles de falso positivo.

Uso (nunca en tu copia de trabajo: en un worktree temporal desde develop):

    git worktree add --detach <tmp> origin/develop
    python skills/ai-code-reviewer/evidence/sembrar.py --raiz <tmp>
    python skills/ai-code-reviewer/scripts/revisar_cambios.py --raiz <tmp> --base origin/develop
    git worktree remove --force <tmp>

Los defectos van marcados con `# DEFECTO <código>` y los controles con `# CONTROL`. La marca de
autoría de IA se arma por partes para que no quede escrita en el repositorio.
"""

import argparse
from pathlib import Path

PYTHON = '''"""Archivo sembrado para probar ai-code-reviewer."""

import logging
from datetime import UTC, datetime
from decimal import Decimal

import requests

log = logging.getLogger(__name__)


def defectos(datos: dict, imagen: bytes) -> object:
    try:
        datos["x"]
    except Exception:  # DEFECTO ERROR-TRAGADO
        pass
    print("depuración")  # DEFECTO PRINT
    total = float(datos["cantidad"])  # DEFECTO FLOAT-CANTIDAD
    ahora = datetime.now()  # DEFECTO FECHA-SIN-ZONA
    requests.get("https://example.org")  # DEFECTO SIN-TIEMPO-LIMITE
    log.info("prevalidacion", extra={"imagen": imagen})  # AVISO AVISO-LOG-SENSIBLE
    try:
        datos["y"]
    except KeyError:  # AVISO AVISO-EXCEPT-PASS
        pass
    return total, ahora


def controles(datos: dict) -> object:
    try:
        datos["x"]
    except Exception:  # CONTROL: registra
        log.exception("fallo")
    try:
        datos["y"]
    except Exception as error:  # CONTROL: usa el error
        return str(error)
    try:
        datos["z"]
    except ValueError:  # CONTROL: relanza
        raise
    requests.get("https://example.org", timeout=5)  # CONTROL
    log.info("ok", extra={"prevalidacionId": "p-1"})  # CONTROL
    return Decimal(datos["cantidad"]), datetime.now(UTC)  # CONTROL
'''

PRUEBAS = '''"""Pruebas sembradas para probar ai-code-reviewer."""

import pytest
from pytest_bdd import scenario


def test_sin_afirmacion():  # DEFECTO PRUEBA-SIN-AFIRMACION
    resultado = 1 + 1


def test_esc_cum_99_sin_etiqueta():  # AVISO AVISO-PRUEBA-SIN-RF
    """ESC-CUM-99: escenario sin la etiqueta del RF."""
    assert True


def test_esc_cum_98_con_etiqueta():  # CONTROL
    """@RF-CUM-01 @ESC-CUM-98: con etiqueta."""
    assert True


def test_rf_cum_01_esc_cum_97_en_el_nombre():  # CONTROL: el RF va en el nombre
    assert True


def test_solo_llama():  # AVISO AVISO-PRUEBA-SIN-AFIRMACION
    int("1")


def test_con_raises():  # CONTROL
    with pytest.raises(ZeroDivisionError):
        1 / 0


@scenario("x.feature", "Escenario")  # CONTROL: pytest-bdd afirma en los pasos
def test_esc_cum_96():
    pass
'''


def markdown() -> str:
    marca = "Co-Authored-" + "By: Cla" + "ude <noreply@example.org>"
    return f"""# Documento sembrado

- DEFECTO REF-INEXISTENTE: `src/rescate/compliance_traceability/adapters/no_existe.py`
- CONTROL: `src/rescate/compliance_traceability/composicion.py`
- DEFECTO ENLACE-ROTO: [ADR inexistente](../architecture/adr/ADR-999.md)
- CONTROL: [ADR-003](../architecture/adr/ADR-003.md)
- AVISO AVISO-PRUEBA-INEXISTENTE: `test_esta_prueba_no_existe`
- CONTROL: `test_esc_cum_01_se_audita_la_creacion_de_una_reserva` y `test_eventos_y_outbox`
- AVISO AVISO-MODELO-IA: el modelo por defecto es `gemini-2.0-flash`
- DEFECTO MARCA-IA: {marca}
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Siembra defectos para ai-code-reviewer")
    parser.add_argument("--raiz", required=True, help="copia de trabajo temporal")
    raiz = Path(parser.parse_args().raiz)
    destinos = {
        "src/rescate/compliance_traceability/application/sembrado.py": PYTHON,
        "tests/compliance_traceability/test_sembrado.py": PRUEBAS,
        "docs/specs/sembrado.md": markdown(),
    }
    for ruta, contenido in destinos.items():
        (raiz / ruta).write_text(contenido, encoding="utf-8")
        print(f"sembrado {ruta}")


if __name__ == "__main__":
    main()
