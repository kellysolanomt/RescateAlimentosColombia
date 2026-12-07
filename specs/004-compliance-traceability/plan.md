# Implementation Plan: Cumplimiento y trazabilidad (CUM) — Entrega 2

**Branch**: `feature/compliance-traceability-e2` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/004-compliance-traceability/spec.md`

## Summary

CUM se construye como el cuarto paquete del monolito modular (ADR-001) sobre la base de la Fase 0, sin tocar `shared/`. Tiene tres piezas:

1. **Auditoría:** un suscriptor del bus recibe los eventos del catálogo que entrega el *outbox*. Los asienta una sola vez por `idEvento`, encadenados con SHA-256, en el esquema `cum`.
2. **Expediente:** consulta por cualquier identificador (lote, reserva, organización). Filtra por rol y verifica la cadena completa.
3. **Prevalidación:** las reglas R-PRE-1..4 son funciones puras del dominio. Un puerto `ExtractorEtiquetas` tiene un adaptador de Gemini con tiempo límite, cortocircuito y validación de esquema. La IA **solo extrae datos** de la etiqueta; CUM los compara con lo declarado, de modo que la IA nunca emite afirmaciones normativas (FR-010).

Las decisiones están en [research.md](research.md); las entidades, en [data-model.md](data-model.md); la API y los eventos, en [contracts/](contracts/).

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

`.specify/memory/constitution.md` todavía es la plantilla: la constitución está asignada a Kelly (K2-06). **Mientras tanto**, el plan se verifica contra los principios ya acordados que la constitución va a formalizar. Cuando se publique, se corre `/speckit-analyze` y cualquier diferencia se corrige y se registra.

| Principio (fuente) | Cómo lo cumple el plan | Estado |
|---|---|---|
| Capas hexagonales; `domain/` y `application/` sin frameworks (ADR-001 reglas 1–2, borrador de Kelly) | Reglas, agregados y casos de uso en Python puro; FastAPI, SQLAlchemy y `google-genai` solo en `adapters/`. La prueba `test_contratos_sin_frameworks` se extiende a los módulos de CUM | ✅ |
| Ningún contexto importa a otro (ADR-001 regla 4) | CUM conoce a los demás solo por `EventoDominio` y por `shared/contratos` | ✅ |
| Un esquema por contexto, sin FK entre esquemas (ADR-002) | Solo tablas `cum.*`; las referencias a lotes, reservas u organizaciones son texto sin FK | ✅ |
| Comunicación por eventos con *outbox*, consumidores idempotentes (ADR-003) | Suscripción al bus; deduplicación por `idEvento` con clave única | ✅ |
| La IA es complementaria y nunca bloquea; nada aprueba ni rechaza (RN-09, RN-12, AGENTS.md regla 6) | Respaldo de reglas ante cualquier falla, sin estado aprobado o rechazado, y la IA solo extrae datos | ✅ |
| Logs JSON con `requestId` y sin secretos (ADR-007, AGENTS.md) | `logging.getLogger(__name__)` con `extra`; la imagen y la clave nunca se registran | ✅ |
| Specs como fuente de verdad, sin copiar RF (acuerdo de Spec Kit en AGENTS.md) | Esta carpeta referencia `docs/specs/compliance-traceability/` por ID | ✅ |
| Todo el código generado con IA y revisado; errores en `revision-humana.md` | Implementación con Claude Code; las entradas `RH-CUM-NN` se registran durante el trabajo | ✅ |

**Re-check post-diseño:** sin violaciones; no hace falta llenar *Complexity Tracking*. Hay una excepción ya aceptada en ADR-001: el tipo `Connection` del protocolo `UnidadDeTrabajo`, bajo `TYPE_CHECKING`.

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

**Structure Decision**: es el mismo esqueleto por contexto que fijó la Fase 0 y que ya usa RES (`domain/`, `application/`, `adapters/`, `composicion.py`). No se edita `main.py` ni `shared/`. La única excepción es la dependencia `google-genai` en `pyproject.toml`, que se agrega en un commit propio.

## Complexity Tracking

No aplica: el Constitution Check no tiene violaciones.
