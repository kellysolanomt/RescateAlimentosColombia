import os
from datetime import UTC, datetime, timedelta
from typing import NamedTuple
from uuid import uuid4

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


# --- Lotes de DON por su contrato público (T024 de DON) ----------------------------------
# Con DON en la aplicación, `deps.inventario` es el inventario real y ya no tiene
# `agregar_lote` ni `lotes`: las pruebas publican por POST /donaciones y leen el saldo por
# GET /lotes/propios, como lo haría un donante. Por defecto identifican al donante con las
# cabeceras X-Actor-* del modo fake, que es el de `cfg`; con AUTENTICACION=iam, pasar
# `cabeceras={"Authorization": "Bearer …", "X-Organizacion-Id": …}` de un donante verificado.


class LoteDePrueba(NamedTuple):
    lote_id: str
    donacion_id: str


def _donante(organizacion: str) -> dict[str, str]:
    return {
        "X-Actor-Usuario": "u-" + organizacion,
        "X-Actor-Organizacion": organizacion,
        "X-Actor-Perfil": "DONANTE",
    }


def _instante(valor: datetime) -> str:
    return valor.astimezone(UTC).isoformat().replace("+00:00", "Z")


@pytest.fixture
def publicar_lote():
    """Devuelve `publicar_lote(cliente, cantidad="40", *, donante="panaderia", ahora=None,
    cabeceras=None, **campos) -> LoteDePrueba(lote_id, donacion_id)`.

    Publica una donación de un lote válido y falla si no queda `Publicado`. Por defecto la
    ventana de recogida ya está abierta (desde una hora antes de `ahora` hasta 48 h
    después), así que se puede reservar y recoger enseguida; la fecha límite queda a 10 días,
    sin alerta de vencimiento. `ahora` es la hora de la app: si la prueba cambia
    `deps.reloj`, pasar `ahora=deps.reloj()`. `campos` reemplaza campos del lote en el
    formato de la API (p. ej. `unidad="kg"`, `categoria="CAT-02"`). `cabeceras` reemplaza la
    identificación fake del donante (modo `iam`); con ella, `donante` no se usa.
    """

    def publicar(
        cliente, cantidad="40", *, donante="panaderia", ahora=None, cabeceras=None, **campos
    ):
        ahora = ahora or datetime.now(UTC)
        fin = ahora + timedelta(hours=48)
        colombia = ahora.astimezone(UTC) - timedelta(hours=5)
        lote = {
            "alimento": "pan",
            "categoria": "CAT-01",
            "cantidad": str(cantidad),
            "unidad": "unidad",
            "pesoUnitarioKg": "0.5",
            "fechaLimite": (colombia + timedelta(days=10)).date().isoformat(),
            "tipoFecha": "duracionMinima",
            "plazoAprovechamiento": _instante(fin),
            "ventanaRecogida": {
                "inicio": _instante(ahora - timedelta(hours=1)),
                "fin": _instante(fin),
            },
            "conservacion": "lugar fresco y seco",
            "declaracionAptitud": True,
            **campos,
        }
        respuesta = cliente.post(
            "/donaciones",
            headers={
                **(cabeceras or _donante(donante)),
                "Idempotency-Key": "lote-" + uuid4().hex,
            },
            json={
                "puntoRecogida": {"direccion": "Cra 10 # 5-20", "municipio": "Funza"},
                "lotes": [lote],
            },
        )
        assert respuesta.status_code == 201, respuesta.text
        cuerpo = respuesta.json()
        [publicado] = cuerpo["lotes"]
        assert publicado["estado"] == "Publicado", publicado["motivos"]
        return LoteDePrueba(publicado["loteId"], cuerpo["donacionId"])

    return publicar


@pytest.fixture
def lote_del_donante():
    """Devuelve `lote_del_donante(cliente, lote_id, *, donante="panaderia", cabeceras=None)
    -> dict`: el lote tal como lo ve su donante en GET /lotes/propios, con `disponible`,
    `comprometida`, `entregada`, `faltante` y `noAprovechada` en texto decimal (usar
    `Decimal(...)`). `cabeceras` funciona igual que en `publicar_lote`."""

    def buscar(cliente, lote_id, *, donante="panaderia", cabeceras=None):
        pagina = 1
        while True:
            respuesta = cliente.get(
                "/lotes/propios",
                params={"pagina": pagina, "tamanoPagina": 50},
                headers=cabeceras or _donante(donante),
            )
            assert respuesta.status_code == 200, respuesta.text
            cuerpo = respuesta.json()
            for lote in cuerpo["lotes"]:
                if lote["loteId"] == lote_id:
                    return lote
            if pagina * 50 >= cuerpo["total"]:
                raise AssertionError(f"{donante} no tiene el lote {lote_id}")
            pagina += 1

    return buscar
