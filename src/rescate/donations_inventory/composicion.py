"""Conecta DON con la aplicación (contratos-frontera §4; research R1).

`proveer` corre antes que cualquier `registrar` (main.py), así que RES recibe el
inventario real en `deps.inventario` sin cambiar su código (SC-005).
"""

from datetime import timedelta
from decimal import Decimal

from rescate.donations_inventory.adapters.api import crear_router
from rescate.donations_inventory.adapters.persistence.memoria import repositorios_en_memoria
from rescate.donations_inventory.adapters.persistence.sql import repositorios_sql
from rescate.donations_inventory.application.consultas import (
    ServicioAvisos,
    ServicioCatalogo,
    ServicioLotesDonante,
)
from rescate.donations_inventory.application.inventario import ServicioInventario
from rescate.donations_inventory.application.publicacion import ServicioPublicacion
from rescate.donations_inventory.application.puertos import Repositorios
from rescate.donations_inventory.domain.categorias import CatalogoCategorias
from rescate.donations_inventory.domain.donacion import Donacion, PuntoRecogida
from rescate.donations_inventory.domain.lote import DatosLote, VentanaRecogida, crear_lote
from rescate.donations_inventory.domain.tiempo import COLOMBIA

# Uso interno de DON (de `proveer` a `registrar` y a las pruebas); no es un puerto entre
# contextos.
_REPOSITORIOS = "donations_inventory.repositorios"
# Puerto que consume CUM (contracts/puertos.md) hasta que el PR-2 lo lleve a shared/.
CATALOGO_CATEGORIAS = "catalogo_categorias"


def repositorios(deps) -> Repositorios:
    return deps.extras[_REPOSITORIOS]


def _sembrar_lote_demo(deps, repos: Repositorios) -> None:
    """Lote de demostración del entorno local sin base, como hacía el fake (quickstart de
    RES y CUM)."""
    ahora = deps.reloj()
    plazo = ahora + timedelta(hours=48)
    datos = DatosLote(
        alimento="pan",
        categoria="CAT-01",
        cantidad=Decimal(40),
        unidad="unidad",
        peso_unitario_kg=Decimal("0.5"),
        fecha_limite=(ahora + timedelta(hours=72)).astimezone(COLOMBIA).date(),
        tipo_fecha="estimada",
        plazo_aprovechamiento=plazo,
        ventana=VentanaRecogida(ahora, plazo),
        conservacion="lugar fresco y seco",
        declaracion_aptitud=True,
    )
    lote = crear_lote(
        datos,
        lote_id="lote-demo-1",
        donacion_id="donacion-demo-1",
        donante_id="org-donante-demo",
        municipio="Funza",
        ahora=ahora,
        declarante="usuario-demo",
    )
    with deps.unidad_de_trabajo() as uow:
        repos.donaciones.guardar(
            uow,
            Donacion(
                "donacion-demo-1",
                "org-donante-demo",
                PuntoRecogida("Cra 10 # 5-20", "Funza"),
                (lote.id,),
                ahora,
                ahora,
            ),
        )
        repos.lotes.guardar(uow, lote)


def proveer(deps) -> None:
    repos = repositorios_sql() if deps.motor is not None else repositorios_en_memoria()
    deps.extras[_REPOSITORIOS] = repos
    deps.extras[CATALOGO_CATEGORIAS] = CatalogoCategorias()
    deps.inventario = ServicioInventario(repos.lotes, lambda: deps.reloj())
    if deps.configuracion.entorno == "local" and deps.motor is None:
        _sembrar_lote_demo(deps, repos)


def registrar(app, deps) -> None:
    repos = repositorios(deps)
    reloj = lambda: deps.reloj()  # noqa: E731
    publicacion = ServicioPublicacion(deps.unidad_de_trabajo, deps.autorizacion, repos, reloj)
    propios = ServicioLotesDonante(deps.unidad_de_trabajo, repos.lotes, reloj)
    catalogo = ServicioCatalogo(deps.unidad_de_trabajo, repos.lotes, reloj)
    avisos = ServicioAvisos(deps.unidad_de_trabajo, deps.autorizacion, repos.avisos)
    app.include_router(crear_router(publicacion, propios, catalogo, avisos, deps.obtener_actor))
