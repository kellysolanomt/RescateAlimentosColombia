# Puertos en proceso — DON, Entrega 2

Contratos de frontera que DON implementa (`docs/architecture/contratos-frontera.md`). Se conectan
en `donations_inventory/composicion.py:proveer` (research R1).

## `GestionInventario` (P1; RF-DON-02..04) — consume RES

Firma fija en `src/rescate/shared/contratos/inventario.py`; DON no la cambia. Lo implementa
`ServicioInventario` (`application/inventario.py`) y lo publica en `deps.inventario`.

| Operación | Orden de validación (research R2) | Resultado | Evento |
|---|---|---|---|
| `comprometer(uow, lote_id, reserva_id, cantidad, clave)` | 1. misma reserva y misma clave con el mismo lote y la misma cantidad: devuelve la original · con otro lote u otra cantidad: `clave_idempotencia_reutilizada` (409) · la misma clave con otra reserva no cuenta como reintento<br>2. `lote_no_encontrado` (404)<br>3. `lote_no_elegible` (409; incluye el plazo o la fecha límite cumplidos con el estado guardado `Publicado`, ESC-DON-11)<br>4. `cantidad_invalida` (422, cantidad ≤ 0)<br>5. `inventario_insuficiente` (409, `detalles.disponible`; no se ajusta solo) | `Asignacion` con id, lote, reserva, donante, cantidad, unidad, ventana y plazo | `InventarioComprometido` |
| `liberar(uow, asignacion_id)` | `asignacion_no_encontrada` (404) · `asignacion_no_comprometida` (409) | `ResultadoLiberacion(volvio_al_disponible)`: verdadero si el lote está vigente por la hora (T4); si no, la cantidad pasa a no aprovechada (T8/T12) | `InventarioLiberado` |
| `consumir(uow, asignacion_id, cantidad_entregada)` | `asignacion_no_encontrada` · `asignacion_no_comprometida` · `lote_no_vigente` (409) · `cantidad_invalida` (422, si no se cumple `0 < e ≤ c`) | `ResultadoConsumo(entregada, faltante)`; el faltante no vuelve al disponible (I-LOT-9) | `InventarioConsumido` |

**Equivalencia con el *fake*:** `InventarioFake` ya compara `(clave, reserva)`, igual que el
adaptador real. La diferencia está en el contenido: con la misma clave y la misma reserva pero
**otro lote u otra cantidad**, el *fake* devuelve la asignación original y el adaptador real la
rechaza (I-LOT-7, FR-007). La
diferencia se corrige en el *fake* con el PR-1 a `shared/` (research R7), antes de cambiar el *fake*
por el adaptador real en `develop`.

**Atomicidad:** las tres operaciones escriben con `uow.conexion` (SQL) o registran `al_revertir`
(memoria) en la unidad de trabajo de RES. Si RES falla después, no queda ni el cambio ni el evento
(ESC-DON-42).

## `CatalogoCategorias` (P3; RF-DON-11) — consume CUM

```text
listar() -> list[Categoria]
Categoria(codigo: str, nombre: str, requiere_cadena_frio: bool)   # dataclass congelada
```

- Se publica en `deps.extras["catalogo_categorias"]`. Devuelve CAT-01..CAT-06 con los nombres de
  `domain.md` §3.3 y `requiere_cadena_frio = False` en todas (ESC-DON-52).
- No usa la unidad de trabajo ni la base: es una constante del dominio.
- El tipo `Protocol` y `Categoria` pasan a `shared/contratos/categorias.py` con el PR-2 (research
  R7). Mientras tanto, CUM puede usar el objeto sin el tipo o seguir con su lista provisional.

## Consumidos por DON

| Puerto | De | Uso |
|---|---|---|
| `PuertoAutorizacion.autorizar` | IAM (`deps.autorizacion`) | `PUBLICAR` al publicar; `ADMINISTRAR` para ver todos los avisos |
| `ProveedorActor` | IAM (`deps.obtener_actor`) | Identifica al actor en todas las rutas |
| `UnidadDeTrabajo` | Fase 0 (`deps.unidad_de_trabajo`) | Una por caso de uso propio; la de RES en `GestionInventario` |
| `reloj` | Fase 0 (`deps.reloj`) | Toda vigencia, elegibilidad y alerta (research R4) |
