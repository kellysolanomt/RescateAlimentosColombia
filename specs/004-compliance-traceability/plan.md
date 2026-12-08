# Implementation Plan: Cumplimiento y trazabilidad (CUM) — Entrega 2

**Branch**: `feature/compliance-traceability-e2` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/004-compliance-traceability/spec.md`

## Summary

CUM se construye como el cuarto paquete del monolito modular (ADR-001) sobre la base de la Fase 0. No modifica `shared/` para registrarse (principio II); el único cambio allí fue el modelo de Gemini por defecto en `shared/config.py` (RH-SHA-04). Tiene tres piezas:

1. **Auditoría:** un suscriptor del bus recibe los eventos del catálogo que entrega el *outbox*. Los asienta una sola vez por `idEvento`, encadenados con SHA-256, en el esquema `cum`.
2. **Expediente:** consulta por cualquier identificador (lote, reserva, organización). Filtra por rol y verifica la cadena completa.
3. **Prevalidación:** las reglas R-PRE-1..4 son funciones puras del dominio. Un puerto `ExtractorEtiquetas` tiene un adaptador de Gemini con tiempo límite, cortocircuito y validación de esquema. La IA **solo extrae datos** de la etiqueta; CUM los compara con lo declarado, de modo que la IA nunca emite afirmaciones normativas (FR-010).

Las decisiones están en [research.md](research.md); las entidades, en [data-model.md](data-model.md); la API y los eventos, en [contracts/](contracts/). El flujo de publicación con prevalidación y respaldo de reglas está en el [diagrama de secuencia](../../docs/architecture/publicacion-prevalidacion.mmd). En E2 el donante llama a CUM por HTTP antes de publicar en DON; el puerto en proceso `PrevalidadorDonaciones` (DON → CUM) sigue pendiente en contratos-frontera.

## Technical Context

**Language/Version**: Python 3.12 (`uv`)

**Primary Dependencies**: FastAPI y Pydantic v2 (solo en `adapters/`), SQLAlchemy Core 2 con psycopg 3 (solo en `adapters/persistence/`), `google-genai` (nueva, solo en `adapters/ia/`)

**Storage**: PostgreSQL 16, esquema `cum` (ADR-002), con migraciones en `compliance_traceability/adapters/persistence/migraciones/`. Sin `DATABASE_URL`, repositorios en memoria con la unidad de trabajo en memoria de la Fase 0

**Testing**: pytest. Pruebas de dominio puras, de aplicación con la unidad de trabajo en memoria, HTTP con `TestClient`, de integración con PostgreSQL (`-m integracion`), y del adaptador de Gemini con un cliente simulado, sin red ni clave. Cada prueba de un escenario cita su `ESC-CUM-NN`

**Target Platform**: contenedor Linux (Docker Compose), el mismo proceso que los demás contextos

**Project Type**: servicio web (paquete de un monolito modular)

**Performance Goals**: objetivos de NFR-CUM-01 y NFR-CUM-02. Si se miden en E2, se reportan como medición de laboratorio con su entorno

**Constraints**: la prevalidación nunca bloquea (RN-09); tiempo límite de la IA de 20 s; cortocircuito tras 5 fallos seguidos durante 60 s; imagen ≤ 5 MB (JPEG, PNG o WebP); no registrar en los logs la imagen ni datos personales

**Scale/Scope**: piloto de 3 municipios. Expediente de hasta unos 1 000 registros por consulta; la cadena completa se verifica en cada consulta (ver research §R3)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Verificado contra la constitución v1.1.0 (`.specify/memory/constitution.md`). Este plan se escribió el 2026-12-06 contra los principios acordados, antes de que se ratificara la constitución; la tabla se rehízo el 2026-12-07 con `/speckit-analyze`.

| Principio | Cómo lo cumple el plan | Estado |
|---|---|---|
| I. Especificación primero y trazable | La spec referencia `docs/specs/compliance-traceability/` por ID. Las pruebas de escenario llevan `@RF-CUM-NN @ESC-CUM-NN` en el *docstring* (pytest-bdd sigue pendiente). RF-CUM-03 y RF-CUM-06 se declaran fuera del alcance de E2 en la spec. **Desviación de proceso:** `/speckit-analyze` corrió después de `implement`, porque la constitución se ratificó cuando CUM ya estaba implementado; ver "Análisis posterior a la implementación" | ⚠️ registrado |
| II. Monolito modular hexagonal | Reglas, agregados y casos de uso en Python puro; FastAPI, SQLAlchemy y `google-genai` solo en `adapters/`. CUM se conecta con `composicion.py`. `hexagonal-guard`: 0 violaciones (los avisos de SQL dinámico interpolan solo la constante `_COLUMNAS`, revisado a mano) | ✅ |
| III. Datos por contexto | Solo tablas `cum.*`; lotes, reservas y organizaciones se referencian por identificador, sin FK | ✅ |
| IV. Contratos de frontera estables | CUM conoce a los demás solo por `EventoDominio` y `shared/contratos`; deduplicación por `idEvento` con clave única. El contrato de `PrevalidadorDonaciones` (DON → CUM) sigue `[PENDIENTE]` en contratos-frontera §6 | ⚠️ parcial |
| V. IA complementaria | La IA vive en `adapters/ia/` detrás de `ExtractorEtiquetas`, con tiempo límite de 20 s, cortocircuito y respaldo de reglas; solo extrae datos y nada aprueba ni rechaza | ✅ |
| VI. Calidad y operación verificables | Ruff y pytest (con `-m integracion` en PostgreSQL); errores de `shared.errores`; logs JSON sin la imagen (prueba de FR-012); NFR-CUM-01/02 son objetivos sin medir en E2 | ✅ |
| VII. Código generado con IA bajo revisión | Implementación con Claude Code; errores en `skills/revision-humana.md` (`RH-CUM-NN`) | ✅ |

**Re-check post-diseño:** sin violaciones de diseño; no hace falta llenar *Complexity Tracking*. Hay una excepción ya aceptada en ADR-001: el tipo `Connection` del protocolo `UnidadDeTrabajo`, bajo `TYPE_CHECKING`.

### Análisis posterior a la implementación (2026-12-07)

`/speckit-analyze` sobre spec, plan y tareas, con la implementación ya fusionada (#12). Hallazgos y cómo se cerraron:

| ID | Severidad | Hallazgo | Cierre |
|---|---|---|---|
| D1 | Crítica | RF-CUM-03 y RF-CUM-06 son MVP sin prueba (principio I) | Constitución 1.1.0 ("cada RF MVP incluido en la entrega"), acordada con Kelly; fuera de alcance declarado en la spec |
| D2 | Crítica | analyze después de implement (principio I) | Registrado aquí; el historial no se reescribe |
| F1 | Alta | Constitution Check contra la plantilla | Tabla rehecha arriba |
| C1 | Alta | La spec daba ESC-CUM-17 por cubierto | Se separa lo probado (reintento con el mismo `idEvento`) de lo pendiente |
| E1 | Alta | Sin cita de `Prevalidacion.datosExtraidos`, `.hallazgos` y `.traza` en tareas | Citas agregadas en T024 y T025 |
| E2, E4 | Media | SC-004 y ESC-CUM-15 sin medición | Declarados objetivos sin medir en la spec |
| E3 | Media | SC-001 solo con eventos publicados contra CUM | Depende de la prueba de punta a punta del grupo |
| E5 | Media | FR-012 sin prueba | `test_los_logs_de_la_prevalidacion_no_llevan_la_imagen`, en la capa de servicio con el extractor simulado. El adaptador Gemini no tiene prueba propia de logs; solo propaga el nombre de la clase de la excepción del SDK (`adapters/ia/gemini.py`), no su mensaje |
| B1 | Media | Caso borde ambiguo sobre `PrevalidacionCompletada` | Precisado: los eventos de prevalidación no se auditan (R2) |
| F2 | Media | Pruebas sin `@RF-CUM` | Etiquetas en los *docstrings* |
| F3, F4 | Baja | "sin tocar `shared/`"; "cita" frente a `regla` | Precisados |

## Project Structure

### Documentation (this feature)

```text
specs/004-compliance-traceability/
├── spec.md
├── plan.md              # este archivo
├── research.md          # decisiones R1–R9
├── data-model.md        # entidades, tablas cum.* y validaciones
├── quickstart.md        # cómo validar de punta a punta
├── contracts/
│   ├── api.md           # endpoints HTTP de CUM
│   └── eventos.md       # eventos consumidos y emitidos
├── checklists/requirements.md
└── tasks.md             # lo genera /speckit-tasks
```

### Source Code (repository root)

```text
src/rescate/compliance_traceability/
├── domain/
│   ├── auditoria.py        # RegistroAuditoria, huella canónica, verificación de cadena
│   ├── prevalidacion.py    # LoteDeclarado, Hallazgo, Prevalidacion, estados y modos
│   └── reglas.py           # R-PRE-1..4 y comparación extraído vs. declarado
├── application/
│   ├── puertos.py          # RepositorioAuditoria, RepositorioPrevalidaciones, ExtractorEtiquetas
│   ├── auditoria.py        # asentar evento, consultar expediente
│   └── prevalidacion.py    # caso de uso de prevalidación con respaldo
├── adapters/
│   ├── api.py              # router /auditoria y /prevalidaciones
│   ├── ia/gemini.py        # ExtractorEtiquetasGemini (tiempo límite, esquema, cortocircuito)
│   └── persistence/
│       ├── auditoria.py    # SQL y memoria
│       ├── prevalidaciones.py
│       └── migraciones/001_cum.sql
└── composicion.py          # registrar(app, deps): router + bus.suscribir(TODOS, ...)

tests/compliance_traceability/
├── test_reglas.py          # dominio puro: R-PRE, comparación, huellas
├── test_auditoria.py       # asentar, deduplicar, expediente, integridad, acceso
├── test_prevalidacion.py   # modos, degradación, cortocircuito, sin aprobado/rechazado
├── test_api.py             # HTTP de punta a punta con la app compartida
└── test_integracion_postgres.py   # -m integracion
```

**Structure Decision**: es el mismo esqueleto por contexto que fijó la Fase 0 y que ya usa RES (`domain/`, `application/`, `adapters/`, `composicion.py`). No se edita `main.py`, y `shared/` solo cambió para el modelo de Gemini por defecto (RH-SHA-04). La otra excepción es la dependencia `google-genai` en `pyproject.toml`, que se agrega en un commit propio.

## Complexity Tracking

No aplica: el Constitution Check no tiene violaciones.
