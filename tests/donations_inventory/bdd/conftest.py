"""Etiquetas originales conservadas, marcas normalizadas para pytest (patrón de IAM)."""

from pathlib import Path

import pytest
from gherkin.parser import Parser

FEATURE = Path(__file__).resolve().parents[3] / "docs/specs/donations-inventory/scenarios.feature"
CARPETA = Path(__file__).resolve().parent


def pytest_configure(config):
    documento = Parser().parse(FEATURE.read_text(encoding="utf-8"))
    for hijo in documento["feature"]["children"]:
        for tag in hijo.get("scenario", {}).get("tags", []):
            nombre = tag["name"].lstrip("@").replace("-", "_")
            config.addinivalue_line("markers", f"{nombre}: etiqueta de la especificación DON")


def pytest_bdd_apply_tag(tag, function):
    getattr(pytest.mark, tag.replace("-", "_"))(function)
    originales = getattr(function, "gherkin_tags", [])
    function.gherkin_tags = [*originales, tag]
    return True


def pytest_collection_modifyitems(items):
    # El conftest de IAM hace lo mismo para todas las pruebas: no se repite la propiedad.
    for item in items:
        if CARPETA not in Path(item.path).parents:
            continue
        tags = getattr(getattr(item, "obj", None), "gherkin_tags", None)
        if tags and not any(nombre == "gherkin_tags" for nombre, _ in item.user_properties):
            item.user_properties.append(("gherkin_tags", ",".join(sorted(tags))))
