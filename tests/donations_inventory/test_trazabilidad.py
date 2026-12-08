"""SC-008 sin pytest-bdd (research R6): cada ESC-DON del alcance tiene una prueba que lo
cita al inicio de su docstring con las mismas etiquetas del .feature.

Convención: la primera línea del docstring es `ESC-DON-08 @RF-DON-02 @RN-02 @RN-08 — …`.
Al cerrar una historia se agrega a HISTORIAS_IMPLEMENTADAS; las que no se hicieron no se
exigen.
"""

import ast
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
FEATURE = RAIZ / "docs" / "specs" / "donations-inventory" / "scenarios.feature"
PRUEBAS = Path(__file__).resolve().parent

ALCANCE: dict[str, tuple[int, ...]] = {
    "US1": (8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 41, 42, 54),
    "US2": (1, 2, 3, 4, 5, 6, 7, 44, 45, 47, 48, 49, 53),
    "US3": (21, 22, 46, 50, 51),
    "US5": (23,),
    "US4": (52,),
    "US6": (24, 25, 26, 40),
}
HISTORIAS_IMPLEMENTADAS: set[str] = {"US1", "US2", "US3", "US5", "US4"}

_ID = re.compile(r"^ESC-DON-\d{2}$")


def _etiquetas_del_feature() -> dict[str, set[str]]:
    etiquetas: dict[str, set[str]] = {}
    for linea in FEATURE.read_text(encoding="utf-8").splitlines():
        partes = linea.split()
        if not partes or not partes[0].startswith("@"):
            continue
        escenario = next((p[1:] for p in partes if p.startswith("@ESC-DON-")), None)
        if escenario:
            etiquetas[escenario] = {p for p in partes if not p.startswith("@ESC-")}
    return etiquetas


def _pruebas_por_escenario() -> dict[str, list[tuple[str, set[str]]]]:
    encontradas: dict[str, list[tuple[str, set[str]]]] = {}
    for archivo in PRUEBAS.glob("test_*.py"):
        for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
            if not isinstance(nodo, ast.FunctionDef) or not nodo.name.startswith("test_"):
                continue
            doc = ast.get_docstring(nodo) or ""
            partes = doc.split("\n", 1)[0].split()
            if partes and _ID.match(partes[0]):
                etiquetas = {p for p in partes[1:] if p.startswith("@")}
                encontradas.setdefault(partes[0], []).append((nodo.name, etiquetas))
    return encontradas


def _exigidos() -> list[str]:
    return sorted(
        f"ESC-DON-{n:02d}" for historia in HISTORIAS_IMPLEMENTADAS for n in ALCANCE[historia]
    )


def test_el_alcance_existe_en_el_feature():
    feature = _etiquetas_del_feature()
    faltan = [
        f"ESC-DON-{n:02d}"
        for numeros in ALCANCE.values()
        for n in numeros
        if f"ESC-DON-{n:02d}" not in feature
    ]
    assert not faltan


@pytest.mark.parametrize("escenario", _exigidos() or ["(ninguna historia cerrada)"])
def test_cada_escenario_del_alcance_tiene_prueba_con_sus_etiquetas(escenario):
    if not escenario.startswith("ESC-"):
        pytest.skip("Aún no hay historias cerradas")
    pruebas = _pruebas_por_escenario().get(escenario)
    assert pruebas, f"{escenario} no tiene prueba con su ID al inicio del docstring"
    esperadas = _etiquetas_del_feature()[escenario]
    malas = [nombre for nombre, etiquetas in pruebas if etiquetas != esperadas]
    assert not malas, f"{escenario}: etiquetas distintas de {sorted(esperadas)} en {malas}"


def test_ninguna_prueba_cita_un_escenario_inexistente():
    feature = _etiquetas_del_feature()
    assert not set(_pruebas_por_escenario()) - set(feature)
