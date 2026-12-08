# Implementation Plan: Donaciones e inventario (DON) — Entrega 2

**Branch**: `feature/donations-inventory-sdd` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/002-donations-inventory/spec.md`

## Summary

DON se construye como el segundo paquete del monolito modular (ADR-001), sobre la base de la Fase 0 y
sin editar `main.py` ni `shared/` (los dos cambios de contrato van por PR aparte, research R7). Tiene
tres piezas, en orden de prioridad:

1. **P1 — Inventario y publicación:**
   - `ServicioInventario` implementa el contrato `GestionInventario` que RES ya consume:
     - bloqueo de fila del lote;
     - idempotencia por reserva y clave;
     - I-LOT-5 garantizado también en la base con una columna generada y un `CHECK`;
     - eventos en la misma transacción que RES.
   - `proveer(deps)` lo pone en `deps.inventario` en lugar del *fake*.
   - La publicación de donaciones es lote por lote, con motivos e idempotencia por
     `Idempotency-Key`, junto con la consulta «mis lotes».
2. **P2 — Catálogo y alertas al publicar:**
   - el catálogo de lotes elegibles por la hora, filtrado y ordenado por fecha límite;
   - la alerta de vencimiento al publicar, con la bandeja de avisos del donante y del administrador.
3. **P3 — Categorías y revisión horaria:**
   - el puerto `CatalogoCategorias` para CUM;
   - la revisión horaria de alertas y recordatorios como tarea del *lifespan* del router, el
     patrón que ya usa RES.

   El puerto de categorías va antes del punto de parada 2 porque RF-DON-11 es `MVP`. Si la
   revisión horaria no alcanza, se omite sin tocar P1 ni P2.

Las decisiones están en [research.md](research.md); las entidades, en [data-model.md](data-model.md);
la API, los eventos y los puertos, en [contracts/](contracts/). Los artefactos de arquitectura del
informe son `docs/architecture/openapi/donations-inventory.json` (K2-01) y
`docs/architecture/modelo-datos-don.md` y `.mmd` (K2-02).

## Technical Context

**Language/Version**: Python 3.12 (`uv`)

**Primary Dependencies**: FastAPI y Pydantic v2 (solo en `adapters/api.py`); SQLAlchemy Core 2 con
psycopg 3 (solo en `adapters/persistence/`). **Ninguna dependencia nueva.**

**Storage**:
- PostgreSQL 16, esquema `don` (ADR-002), con la migración
  `donations_inventory/adapters/persistence/migraciones/001_don.sql`.
- Sin `DATABASE_URL`, repositorios en memoria con la unidad de trabajo en memoria de la Fase 0.

**Testing**: pytest, en cuatro niveles:
- dominio puro;
- aplicación con `UnidadDeTrabajoEnMemoria`;
- HTTP con `TestClient`;
- integración con PostgreSQL (`-m integracion`): concurrencia, `CHECK` de I-LOT-5 y reversión.

Cada prueba de un escenario se llama `test_esc_don_NN_…` y su docstring empieza con
`ESC-DON-NN @RF-DON-MM`. `test_trazabilidad.py` verifica la cobertura sin pytest-bdd (research R6).

**Target Platform**: contenedor Linux (Docker Compose), el mismo proceso que los demás contextos

**Project Type**: servicio web (paquete de un monolito modular)

**Performance Goals**: objetivos de NFR-DON-01:
- catálogo: P95 ≤ 500 ms y P99 ≤ 1 000 ms a 15 RPS;
- `comprometer`: P95 ≤ 100 ms y P99 ≤ 250 ms a 20 RPS con contención.

Y de NFR-DON-02: 99,5 % mensual, 503 en ≤ 2 s ante la caída de PostgreSQL y avisos ≤ 2 h después de
su condición. Si se miden en E2, se reportan como medición de laboratorio con su entorno; no se
inventan.

**Constraints**:
- La elegibilidad siempre se calcula por la hora (`deps.reloj`) dentro de la transacción.
- Cantidades en `Decimal` y `numeric`, y como texto en JSON.
- Hora de Colombia con desfase fijo UTC−5 (research R4).
- La publicación no llama a CUM (RN-09).
- Ningún log lleva tokens.

**Scale/Scope**: piloto de 3 municipios. El catálogo pagina hasta 50 lotes por página. La revisión
horaria recorre solo los lotes alertables por un índice parcial.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Verificado contra `.specify/memory/constitution.md` v1.0.0.

| Principio | Cómo lo cumple el plan | Estado |
|---|---|---|
| I. Especificación primero y trazable | Carpeta `specs/002-donations-inventory`. La spec referencia los IDs de E1, y el cambio de I-LOT-3 (`plazo_vencido`) se llevó a `domain.md`, `requirements.md`, `scenarios.feature` (ESC-DON-53) y `traceability.csv` en este mismo cambio. Las pruebas conservan `@RF-DON` (R6). DON no tiene código previo a la spec. La regla «cada RF `MVP` tiene al menos una prueba» se aplica al alcance del prototipo (`plan-entrega-2.md`, «Alcance del prototipo»): RF-DON-01 a 06, 10 y 11. RF-DON-07 (`MVP` en E1) queda fuera de E2 por la aclaración del 2026-12-06 y se documenta como pendiente en el quickstart (T070), sin prueba | ✅ |
| II. Monolito modular hexagonal | `domain/` y `application/` en Python puro; FastAPI y SQLAlchemy solo en `adapters/`. Conexión solo por `composicion.py` (`proveer`, `registrar`). La tarea horaria usa el *lifespan* del router, sin tocar `main.py` (R5). `hexagonal-guard` antes de cada PR | ✅ |
| III. Datos por contexto | Solo tablas `don.*`; `donante_id` y `reserva_id` son texto sin FK; las llaves foráneas son internas de `don`. Migración propia `001_don.sql` | ✅ |
| IV. Contratos de frontera estables | `GestionInventario` se implementa sin cambiar su firma. Los dos cambios de contrato (código `clave_idempotencia_reutilizada` y puerto `CatalogoCategorias`) van por PR-1 y PR-2 a `shared/`, revisados por Jose y David, con un sustituto local mientras tanto (R7). Eventos solo del catálogo v1, en la misma transacción | ✅ |
| V. IA complementaria | DON no usa IA y no espera la prevalidación de CUM (FR-003) | ✅ |
| VI. Calidad y operación verificables | Ruff, pytest e integración marcada; errores de `shared.errores` con códigos snake_case; logs con `extra`; 503 e idempotencia por clave (ADR-005); `Decimal`; los NFR son objetivos. TODO(PYTEST_BDD): se resuelve con la convención de R6 hasta que llegue `spec-to-tests` | ✅ |
| VII. Código 100 % generado con IA | La implementación la genera Claude Code. Los errores detectados se registran como `RH-DON-NN` en `skills/revision-humana.md` | ✅ |

**Re-check post-diseño:** sin violaciones; no hace falta llenar *Complexity Tracking*. Se usa la
excepción ya aceptada en ADR-001 (el tipo `Connection` bajo `TYPE_CHECKING` en `UnidadDeTrabajo`).

## Project Structure

### Documentation (this feature)

```text
specs/002-donations-inventory/
├── spec.md
├── plan.md              # este archivo
├── research.md          # decisiones R1–R9
├── data-model.md        # entidades, tablas don.* y validaciones
├── quickstart.md        # cómo validar de punta a punta
├── contracts/
│   ├── api.md           # endpoints HTTP de DON
│   ├── eventos.md       # eventos emitidos
│   └── puertos.md       # GestionInventario y CatalogoCategorias
├── checklists/requirements.md
└── tasks.md             # lo genera /speckit-tasks

docs/architecture/
├── openapi/donations-inventory.json   # K2-01
├── modelo-datos-don.md                # K2-02
└── modelo-datos-don.mmd
```

### Source Code (repository root)

```text
src/rescate/donations_inventory/
├── domain/
│   ├── lote.py             # Lote, Asignacion, VO, vigencia/elegibilidad, invariantes, alerta
│   ├── donacion.py         # Donacion, PuntoRecogida, municipios del piloto
│   ├── categorias.py       # CAT-01..06 (constante) y Categoria
│   ├── tiempo.py           # COLOMBIA (UTC−5) y limite_utc(fecha)
│   └── errores.py          # ClaveIdempotenciaReutilizada local hasta el PR-1
├── application/
│   ├── puertos.py          # RepositorioLotes, RepositorioDonaciones, RepositorioAvisos
│   ├── inventario.py       # ServicioInventario (implementa GestionInventario)       P1
│   ├── publicacion.py      # ServicioPublicacion (+ alerta al publicar en P2)        P1
│   ├── consultas.py        # lotes propios (P1), catálogo (P2), avisos (P2)
│   └── revision_alertas.py # RevisionAlertas                                       P3
├── adapters/
│   ├── api.py              # router /donaciones, /lotes, /lotes/propios, /avisos
│   └── persistence/
│       ├── sql.py          # repositorios sobre uow.conexion
│       ├── memoria.py      # repositorios con al_revertir
│       └── migraciones/001_don.sql
├── revision_alertas.py     # __main__ para ejecutar la revisión a mano               P3
└── composicion.py          # proveer(deps): inventario, extras; registrar(app, deps)

tests/donations_inventory/
├── test_dominio.py              # invariantes, vigencia por la hora, alerta
├── test_inventario.py           # US1 con memoria: ESC-DON-08..20, 41, 42, 54
├── test_publicacion.py          # US2: ESC-DON-01..07, 44, 45, 47..49, 53
├── test_catalogo.py             # US3: ESC-DON-21, 22, 46, 50, 51
├── test_avisos.py               # US5: ESC-DON-23 (plataforma) y negativos
├── test_categorias.py           # US4: ESC-DON-52                                    P3
├── test_revision_alertas.py     # US6: ESC-DON-24..26, 40                            P3
├── test_api.py                  # HTTP de punta a punta con la app compartida
├── test_res_con_inventario_real.py  # SC-005
├── test_trazabilidad.py         # SC-008 con docstrings (research R6)
├── bdd/test_don_bdd.py          # pytest-bdd: ESC-DON-01, 48, 08, 13, 14, 18 (fase 10)
└── test_integracion_postgres.py # -m integracion: ESC-DON-09, CHECK I-LOT-5, ESC-DON-42
```

**Structure Decision**: el esqueleto por contexto de la Fase 0, el mismo de RES y CUM. No se edita
`main.py`, `shared/` (salvo los PR-1 y PR-2, que van aparte) ni `pyproject.toml`.

## Orden de construcción

Cada fase deja el sistema funcionando. De las P3, solo la fase 7 (US6) es opcional; la fase 6 (US4)
se hace antes del punto de parada 2 porque RF-DON-11 es `MVP`.

| Fase | Historia | Entrega | Depende de |
|---|---|---|---|
| 1 | — | Dominio (`lote.py`, `tiempo.py`, `donacion.py`), puertos, repositorio en memoria, migración `001_don.sql` y repositorio SQL | — |
| 2 | US1 (P1) | `ServicioInventario` y `proveer(deps)`. Las pruebas de RES pasan con el adaptador real (SC-005). Concurrencia en PostgreSQL | Fase 1 |
| 3 | US2 (P1) | `ServicioPublicacion`, `POST /donaciones` con idempotencia, `GET /lotes/propios` | Fase 1 |
| 4 | US3 (P2) | `GET /lotes` (catálogo) | Fase 3 |
| 5 | US5 (P2) | Alerta al publicar, `don.aviso`, `GET /avisos` | Fase 3 |
| 6 | US4 (P3) | `CatalogoCategorias` en `deps.extras` | Fase 1 |
| 7 | US6 (P3) | `RevisionAlertas`, *lifespan* en `registrar`, `__main__` | Fase 5 |
| — | PR-1 y PR-2 | Contratos en `shared/` (research R7); se pueden abrir en paralelo con las fases 2 y 6 | — |

## Dependencias externas y pendientes

- **Jose (RES):**
  - revisar el PR-1: el código `clave_idempotencia_reutilizada` en el contrato y en
    `InventarioFake` (research R7);
  - recibir el aviso de la decisión de I-LOT-4 (P-DON-05, punto 2).
- **David (CUM):**
  - revisar el PR-2;
  - decidir si usa `deps.extras["catalogo_categorias"]` y el `donanteId` de los eventos de
    inventario (contracts/eventos.md).
- **Yeiner (IAM):** el adaptador real de autorización reemplaza `AutorizacionFake` sin cambios en
  DON; la Skill `spec-to-tests` permitiría migrar a pytest-bdd.
- **Equipo:** la hora de corte de la fecha límite sigue `[PENDIENTE]` en `domain.md` §7. El plan
  usa el fin del día en Colombia (FR-005).

## Complexity Tracking

No aplica: el Constitution Check no tiene violaciones.
