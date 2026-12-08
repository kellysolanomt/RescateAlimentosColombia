# Eventos — DON, Entrega 2

Catálogo: `src/rescate/shared/contratos/eventos.py` (versión 1), documentado en
`docs/architecture/contratos-frontera.md` §3. DON no agrega ni cambia eventos del catálogo en E2.
Todos se registran con `uow.registrar_evento` en la misma transacción que el cambio (FR-011), con
`contexto = "DON"`, `agregadoId = loteId` y `actorId` = el usuario que publica, o nulo cuando el
cambio llega desde RES o desde la revisión horaria.

## Emitidos

| Tipo | Cuándo | Campos obligatorios (v1) | Campos adicionales de DON |
|---|---|---|---|
| `LotePublicado` | T1, uno por cada lote que queda `Publicado` (ninguno por los `Borrador`) | `loteId`, `donacionId`, `donanteId`, `categoria`, `unidad`, `cantidad`, `plazoAprovechamiento`, `fechaLimite` | `tipoFecha`, `municipio`, `pesoUnitarioKg` |
| `InventarioComprometido` | `comprometer` (T2, T3); **no** en el reintento idempotente | `loteId`, `asignacionId`, `reservaId`, `cantidad`, `unidad`, `disponibleRestante` | `donanteId`, `estadoNuevo` |
| `InventarioLiberado` | `liberar` (T4, T8/T12 por la hora) | `loteId`, `asignacionId`, `reservaId`, `cantidad`, `unidad`, `volvioAlDisponible` | `donanteId`, `estadoNuevo` |
| `InventarioConsumido` | `consumir` | `loteId`, `asignacionId`, `reservaId`, `cantidadEntregada`, `cantidadFaltante`, `unidad` | `donanteId` |
| `AlertaVencimientoEmitida` | Al publicar (historia 5) o en la revisión horaria (historia 6), una vez por lote y tipo | `loteId`, `donanteId`, `tipoAlerta` (`alertaVencimiento` · `recordatorioFinal`) | `fechaLimite`, `tipoFecha`, `disponible` |

- **`donanteId` en los eventos de inventario:** se agrega como campo adicional (el catálogo lo
  permite) para que CUM pueda mostrar esos registros al donante participante. Atiende la «nota de
  acceso» de `specs/004-compliance-traceability/contracts/eventos.md`; usarlo como participante es
  decisión de David.
- **Sin evento:** el rechazo de un compromiso, la liberación o el consumo repetidos
  (`asignacion_no_comprometida`), y cualquier operación que se revierta (SC-004, ESC-DON-42).
- **No se emiten en E2:** `LoteRetirado`, `LoteCerrado` ni `LoteVencido` (Supuestos de la spec).

## Consumidos

Ninguno. DON no se suscribe al bus (`domain.md` §4.2): RES le pide los cambios por
`GestionInventario` dentro de su transacción.
