"""Etiquetas originales conservadas, marcas normalizadas para pytest."""

from pathlib import Path

import pytest
from gherkin.parser import Parser

FEATURE = Path(__file__).resolve().parents[3] / "docs/specs/identity-access/scenarios.feature"


def pytest_configure(config):
    documento = Parser().parse(FEATURE.read_text(encoding="utf-8"))
    for hijo in documento["feature"]["children"]:
        for tag in hijo.get("scenario", {}).get("tags", []):
            nombre = tag["name"].lstrip("@").replace("-", "_")
            config.addinivalue_line("markers", f"{nombre}: etiqueta de la especificación IAM")


def pytest_bdd_apply_tag(tag, function):
    getattr(pytest.mark, tag.replace("-", "_"))(function)
    originales = getattr(function, "gherkin_tags", [])
    function.gherkin_tags = [*originales, tag]
    return True


def pytest_collection_modifyitems(items):
    for item in items:
        tags = getattr(getattr(item, "obj", None), "gherkin_tags", None)
        if tags:
            item.user_properties.append(("gherkin_tags", ",".join(sorted(tags))))
