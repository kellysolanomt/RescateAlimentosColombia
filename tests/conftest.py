import os

import pytest

from rescate.shared.config import Configuracion


@pytest.fixture
def cfg() -> Configuracion:
    """Configuración de pruebas: memoria, sin publicador en segundo plano."""
    return Configuracion(
        _env_file=None,
        entorno="pruebas",
        database_url=None,
        outbox_intervalo_s=0,
        nivel_log="DEBUG",
    )


@pytest.fixture
def url_bd() -> str:
    url = os.environ.get("DATABASE_URL")
    if not url:
        pytest.skip("Requiere PostgreSQL: defina DATABASE_URL (ver README)")
    return url
