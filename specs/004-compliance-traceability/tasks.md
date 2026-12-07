---

description: "Tareas de implementación de CUM para la Entrega 2"
---

# Tasks: Cumplimiento y trazabilidad (CUM) — Entrega 2

**Input**: Design documents from `specs/004-compliance-traceability/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: se incluyen, porque SC-006 exige una prueba automática por escenario incluido. Cada prueba cita su `ESC-CUM-NN` en el nombre o el *docstring*.

**Organization**: por relato de usuario (US1 auditoría, US2 expediente, US3 prevalidación).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: se puede hacer en paralelo (otro archivo, sin dependencias pendientes)
- **[Story]**: relato al que pertenece (US1, US2, US3)

## Phase 1: Setup

- [X] T001 Agregar `google-genai` a `dependencies` en `pyproject.toml` y actualizar `uv.lock` (`uv add google-genai`), en un commit propio (plan, Technical Context)
- [X] T002 [P] Crear los módulos vacíos del árbol del plan en `src/rescate/compliance_traceability/` (`domain/auditoria.py`, `domain/prevalidacion.py`, `domain/reglas.py`, `application/puertos.py`, `application/auditoria.py`, `application/prevalidacion.py`, `adapters/api.py`, `adapters/ia/__init__.py`, `adapters/ia/gemini.py`, `adapters/persistence/auditoria.py`, `adapters/persistence/prevalidaciones.py`) y `tests/compliance_traceability/__init__.py`

## Phase 2: Foundational

- [X] T003 Escribir la migración `src/rescate/compliance_traceability/adapters/persistence/migraciones/001_cum.sql` con `cum.registro_auditoria` y `cum.prevalidacion`, según las tablas de data-model.md (`RegistroAuditoria.idEvento` único, GIN en `RegistroAuditoria.referencias`, sin FK a otros esquemas)
- [X] T004 Definir los puertos `RepositorioAuditoria`, `RepositorioPrevalidaciones` y `ExtractorEtiquetas` con sus errores `IATiempoAgotado`, `IAErrorProveedor`, `IASalidaInvalida` e `IADeshabilitada` en `src/rescate/compliance_traceability/application/puertos.py` (research R7), sin frameworks
- [X] T005 Crear `src/rescate/compliance_traceability/composicion.py` con `registrar(app, deps)`, que monte el router y suscriba el manejador de auditoría a `TODOS` (research R1). Los repositorios son SQL si `deps.motor` existe y en memoria si no
- [X] T006 [P] Extender `tests/shared/test_contratos_sin_frameworks.py` para que también importe `rescate.compliance_traceability.domain.*` y `rescate.compliance_traceability.application.*` sin cargar frameworks (plan, Constitution Check)

**Checkpoint**: la app arranca con CUM registrado y aplica la migración `cum`.

## Phase 3: User Story 1 — Toda operación queda auditada (P1) 🎯 MVP

**Goal**: cada evento auditable produce exactamente un registro encadenado (RF-CUM-01).

**Independent Test**: despachar eventos del catálogo al manejador y verificar un registro por `idEvento` con su huella encadenada.

### Tests for User Story 1

- [X] T007 [P] [US1] Pruebas de dominio en `tests/compliance_traceability/test_reglas.py`: contenido canónico estable (claves ordenadas, Decimal y fechas en texto), huella génesis y encadenamiento (data-model.md `RegistroAuditoria.huella`, I-AUD-3)
- [X] T008 [P] [US1] Pruebas de aplicación en `tests/compliance_traceability/test_auditoria.py`: ESC-CUM-01 (`ReservaCreada` asentada con actor, entidad, cambio y huella encadenada), ESC-CUM-02 (mismo `idEvento` dos veces = un registro), tipo no auditable ignorado sin error, y asientos concurrentes sin bifurcar la cadena (hilos sobre el repositorio en memoria)

### Implementation for User Story 1

- [X] T009 [US1] Implementar `RegistroAuditoria`, `contenido_canonico`, `calcular_huella` y `HUELLA_GENESIS` en `src/rescate/compliance_traceability/domain/auditoria.py` (data-model.md `RegistroAuditoria.*`, research R3)
- [X] T010 [US1] Implementar la lista de tipos auditables y la extracción de `referencias` y `participantes` según contracts/eventos.md en `src/rescate/compliance_traceability/domain/auditoria.py` (data-model.md `RegistroAuditoria.referencias`, `RegistroAuditoria.participantes`; research R2, R5)
- [X] T011 [US1] Implementar el caso de uso `asentar_evento(evento)` con deduplicación por `idEvento` en `src/rescate/compliance_traceability/application/auditoria.py` (research R4), con `log.info("evento_auditado", ...)`
- [X] T012 [US1] Implementar `RepositorioAuditoriaEnMemoria` (con candado y `al_revertir`) y `RepositorioAuditoriaSql` (`pg_advisory_xact_lock`, última huella, inserción) en `src/rescate/compliance_traceability/adapters/persistence/auditoria.py` (research R3, R4)

**Checkpoint**: crear una reserva en la app deja `ReservaCreada` e `InventarioComprometido` auditados.

## Phase 4: User Story 2 — Expediente consultable (P1)

**Goal**: consultar el expediente con control por rol y verificación de integridad (RF-CUM-02).

**Independent Test**: con registros sembrados, consultar como administrador, participante y ajeno; alterar un registro y ver la ruptura.

### Tests for User Story 2

- [X] T013 [P] [US2] Pruebas en `tests/compliance_traceability/test_auditoria.py`: el expediente de un lote incluye sus reservas en orden; ESC-CUM-03 (receptora ajena → `NoAutorizado` y `ConsultaHistorialDenegada` asentada); el participante ve solo sus registros; ESC-CUM-04 (registro alterado → `integra = false` con la secuencia del primero roto)
- [X] T014 [P] [US2] Prueba HTTP en `tests/compliance_traceability/test_api.py`: `GET /auditoria/expedientes/{id}` con 200, 403 `no_participante` y 404 para el administrador (contracts/api.md)

### Implementation for User Story 2

- [X] T015 [US2] Implementar `verificar_cadena(registros)` en `src/rescate/compliance_traceability/domain/auditoria.py` (research R3; data-model.md Expediente)
- [X] T016 [US2] Implementar el caso de uso `consultar_expediente(actor, identificador)` con las reglas de acceso de research R5 y el asiento de la consulta negada en su propia transacción, en `src/rescate/compliance_traceability/application/auditoria.py`
- [X] T017 [US2] Agregar `buscar_por_referencia` y `todos_en_orden` a los dos repositorios en `src/rescate/compliance_traceability/adapters/persistence/auditoria.py`
- [X] T018 [US2] Implementar `GET /auditoria/expedientes/{identificador}` en `src/rescate/compliance_traceability/adapters/api.py` según contracts/api.md, con los errores de `shared/errores.py`

**Checkpoint**: el expediente responde y detecta alteraciones.

## Phase 5: User Story 3 — Prevalidación consultiva (P2)

**Goal**: reglas siempre; IA sobre la imagen con respaldo; nunca aprobado ni rechazado (RF-CUM-04, RF-CUM-05).

**Independent Test**: prevalidar con extractor simulado (responde, tarda, falla, salida inválida, deshabilitado) y verificar modo, estado, motivo y hallazgos.

### Tests for User Story 3

- [X] T019 [P] [US3] Pruebas de reglas en `tests/compliance_traceability/test_reglas.py`: ESC-CUM-12 (R-PRE-1, fecha vencida), R-PRE-2 (categoría fuera de CAT-01..06), ESC-CUM-09 y ESC-CUM-30 (R-PRE-3 para `vencimiento` y `duracionMinima`, no para `estimada`), R-PRE-4 (cantidad ≤ 0 o unidad desconocida) y el límite del final del día en hora de Colombia (research R8)
- [X] T020 [P] [US3] Pruebas de aplicación en `tests/compliance_traceability/test_prevalidacion.py`: ESC-CUM-08 (`IA-FECHA` y `porConfirmar`), ESC-CUM-11 (tiempo agotado → `Degradada`, `Reglas`, `Timeout`), salida inválida, error del proveedor, IA deshabilitada, sin imagen → `Completada` en `Reglas`, ESC-CUM-10 (ningún estado aprobado o rechazado en ningún caso) y emisión de `PrevalidacionCompletada` o `PrevalidacionDegradada`; los logs no llevan la imagen (FR-012, agregada tras `/speckit-analyze`)
- [X] T021 [P] [US3] Pruebas del adaptador en `tests/compliance_traceability/test_prevalidacion.py`: `ExtractorEtiquetasGemini` con cliente simulado (JSON válido, JSON fuera de esquema, excepción, demora mayor al límite) y ESC-CUM-16 (5 fallos seguidos abren el circuito durante 60 s y responden al instante con reloj simulado)
- [X] T022 [P] [US3] Prueba HTTP en `tests/compliance_traceability/test_api.py`: `POST /prevalidaciones` (201 con `modo` y `hallazgos`, 422 con imagen grande o de tipo no admitido, 403 si no es donante) y `GET /prevalidaciones/{id}` (contracts/api.md)

### Implementation for User Story 3

- [X] T023 [US3] Implementar `LoteDeclarado`, `DatosExtraidos`, `Hallazgo`, `Prevalidacion` y sus enums en `src/rescate/compliance_traceability/domain/prevalidacion.py` (data-model.md `Prevalidacion.modo`, `Prevalidacion.estado`, `Prevalidacion.motivoDegradacion`, `LoteDeclarado.*`, `Hallazgo.*`)
- [X] T024 [US3] Implementar R-PRE-1..4 y la comparación de datos extraídos contra lo declarado (`IA-FECHA`, `IA-TIPO-FECHA`, `IA-SIN-FECHA`) en `src/rescate/compliance_traceability/domain/reglas.py` (data-model.md `Hallazgo.*`, `Prevalidacion.hallazgos`; research R6, R8)
- [X] T025 [US3] Implementar el caso de uso `prevalidar(actor, lote_declarado, imagen)` con la tabla de estados de data-model.md, la traza, el guardado y el registro del evento en la misma unidad de trabajo, en `src/rescate/compliance_traceability/application/prevalidacion.py` (data-model.md `Prevalidacion.datosExtraidos`, `Prevalidacion.hallazgos`, `Prevalidacion.traza`; research R9), con logs sin la imagen
- [X] T026 [US3] Implementar `ExtractorEtiquetasGemini` (SDK `google-genai`, esquema JSON, tiempo límite de 20 s) y `ConCortocircuito` en `src/rescate/compliance_traceability/adapters/ia/gemini.py` (research R7)
- [X] T027 [US3] Implementar `RepositorioPrevalidaciones` en memoria y SQL en `src/rescate/compliance_traceability/adapters/persistence/prevalidaciones.py` (data-model.md `cum.prevalidacion`)
- [X] T028 [US3] Implementar `POST /prevalidaciones` y `GET /prevalidaciones/{id}` con los modelos Pydantic del contrato en `src/rescate/compliance_traceability/adapters/api.py` (contracts/api.md), y conectar el extractor en `composicion.py` según `deps.configuracion.gemini_api_key`

**Checkpoint**: la prevalidación responde en todos los modos y nunca bloquea.

## Phase 6: Polish & Cross-Cutting

- [X] T029 Prueba de integración en `tests/compliance_traceability/test_integracion_postgres.py` (`-m integracion`): migración, asiento y deduplicación con PostgreSQL, alteración directa con `UPDATE` detectada por el expediente, y prevalidación guardada con su evento en el *outbox*
- [X] T030 [P] Exportar el OpenAPI de CUM a `docs/architecture/openapi/compliance-traceability.json`
- [X] T031 [P] Escribir `src/rescate/compliance_traceability/README.md` (cómo probar, políticas provisionales de research R8 y límites conocidos de R2 y contracts/eventos.md)
- [X] T032 [P] Registrar en `skills/revision-humana.md` las entradas `RH-CUM-NN` reales que aparezcan durante la implementación, y en `docs/specs/compliance-traceability/prompt-logbook.md` la sesión de E2
- [X] T033 Ejecutar quickstart.md completo (pruebas, Ruff, flujo manual y alteración en PostgreSQL) y anotar el resultado en el PR

## Dependencies & Execution Order

- **Setup (T001–T002)** → **Foundational (T003–T006)** → relatos.
- **US1 (T007–T012)** no depende de los demás relatos.
- **US2 (T013–T018)** depende del dominio y los repositorios de US1 (T009, T012).
- **US3 (T019–T028)** solo depende de Foundational: se puede hacer en paralelo con US1 y US2.
- **Polish (T029–T033)** al final.

## Parallel Example

```text
Tras Foundational:
  US1: T007, T008 (pruebas) → T009 → T010 → T011 → T012
  US3: T019, T020, T021 (pruebas) → T023 → T024 → T025 → T026 → T027 → T028
```

## Implementation Strategy

1. **MVP:** Setup, Foundational, US1 y US2. Con eso, el flujo de punta a punta de la sustentación termina en "auditoría consultable".
2. **Incremento:** US3. Primero las reglas, que ya cumplen RN-09 sin IA, y luego el adaptador de Gemini.
3. **Cierre:** integración con PostgreSQL, OpenAPI, README y evidencia (RH, bitácora).
