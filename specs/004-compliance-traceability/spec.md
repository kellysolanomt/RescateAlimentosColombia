# Feature Specification: Cumplimiento y trazabilidad (CUM) — Entrega 2

**Feature Branch**: `feature/compliance-traceability-e2`

**Created**: 2026-12-06

**Status**: Draft

**Input**: User description: "CUM para la Entrega 2: auditoría de los eventos de los demás contextos con cadena de huellas, expediente consultable de la donación y prevalidación consultiva de un lote con IA y respaldo de reglas. Referencia los RF-CUM de la Entrega 1 sin copiarlos."

**Fuente de verdad del dominio:** `docs/specs/compliance-traceability/` (`domain.md`, `requirements.md`, `scenarios.feature`). Esta spec define **qué parte** de ese contexto se construye en la Entrega 2 y la referencia por ID (`RF-CUM-NN`, `NFR-CUM-NN`, `RN-NN`, `ESC-CUM-NN`, invariantes `I-…`). Si algo aquí contradice esos archivos, mandan ellos y se corrige esta spec.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Toda operación de los demás contextos queda auditada (Priority: P1)

Cada vez que IAM, DON o RES cambian una cantidad o un estado (publicar un lote, comprometer inventario, crear o cancelar una reserva, registrar la recogida, confirmar la recepción, verificar una organización), CUM deja un registro inmutable con quién, cuándo, sobre qué entidad y qué cambió, encadenado a los anteriores para poder demostrar que nadie lo alteró.

**Why this priority**: es la base de los otros dos relatos (el expediente se arma con estos registros) y es la evidencia que exige RN-08. Sin ella, la prueba de punta a punta no puede terminar en "auditoría consultable".

**Independent Test**: publicar eventos del catálogo contra el contexto (sin IAM, DON ni RES reales) y comprobar que cada uno produce exactamente un registro con su huella encadenada.

**Acceptance Scenarios** (RF-CUM-01):

1. ESC-CUM-01: **Given** una reserva creada en RES, **When** CUM recibe `ReservaCreada`, **Then** existe un registro con actor, fecha, entidad y cambio, y su huella encadena con el registro anterior.
2. ESC-CUM-02: **Given** un evento ya registrado, **When** llega otra vez con el mismo identificador, **Then** no se crea un segundo registro (RN-07, I-AUD-2).

---

### User Story 2 - Expediente consultable de una donación (Priority: P1)

El administrador consulta el expediente de cualquier lote, reserva u organización: la secuencia cronológica de lo que pasó, con su actor, y si la cadena de huellas está íntegra. El donante y la receptora ven solo el expediente de las operaciones en que participan.

**Why this priority**: es el cierre del flujo de punta a punta de la sustentación ("auditoría consultable") y lo que convierte los registros en evidencia útil ante terceros.

**Independent Test**: con registros sembrados, consultar como administrador, como participante y como ajeno; alterar un registro directamente en el almacenamiento y comprobar que la consulta lo señala.

**Acceptance Scenarios** (RF-CUM-02):

1. **Given** un lote con publicación, reserva y recogida auditadas, **When** el administrador consulta su expediente, **Then** ve los registros en orden cronológico y la indicación de que la cadena está íntegra.
2. ESC-CUM-03: **Given** una entrega entre otras dos organizaciones, **When** una receptora ajena consulta su expediente, **Then** se le niega el acceso y el intento queda auditado.
3. ESC-CUM-04: **Given** un registro alterado fuera de la aplicación, **When** se consulta el expediente, **Then** la consulta indica que la cadena no está íntegra y desde qué registro.

---

### User Story 3 - Prevalidación consultiva de un lote antes de publicarlo (Priority: P2)

Antes de publicar, el donante pide una prevalidación del lote que está declarando. Siempre recibe los hallazgos de las reglas deterministas R-PRE-1..4; si la IA está disponible, recibe además los hallazgos de la IA. El resultado nunca aprueba ni rechaza el lote, y si la IA falla, tarda o responde algo inválido, la prevalidación termina con solo las reglas y el donante puede seguir.

**Why this priority**: es la única pieza de IA del prototipo y la que pide la Entrega 2 (separar las llamadas a la IA y decir qué funciona con agentes), pero el flujo de punta a punta funciona sin ella gracias al respaldo de reglas (RN-09).

**Independent Test**: prevalidar lotes declarados con la IA deshabilitada, con un proveedor simulado que responde bien, que tarda más del límite y que devuelve una salida fuera de esquema; comprobar modo, estado, hallazgos y que nunca hay "aprobado" ni "rechazado".

**Acceptance Scenarios** (RF-CUM-04, RF-CUM-05, NFR-CUM-01):

1. ESC-CUM-11: **Given** la IA no responde dentro del límite, **When** el donante pide la prevalidación, **Then** termina `Degradada`, en modo `Reglas`, con el motivo y los hallazgos de R-PRE-1..4, y el donante puede publicar.
2. ESC-CUM-12: **Given** un lote con la fecha límite ya pasada, **When** se prevalida, **Then** R-PRE-1 lo señala como `IncumpleRegla`.
3. ESC-CUM-09 y ESC-CUM-30: **Given** un lote con menos de 5 días para la fecha límite, **When** se prevalida, **Then** R-PRE-3 advierte solo si el tipo de fecha es `vencimiento` o `duracionMinima`, no si es `estimada`.
4. ESC-CUM-08: **Given** la IA disponible y una etiqueta cuya fecha no coincide con la declarada, **When** se prevalida, **Then** el resultado incluye ese hallazgo de la IA y el dato extraído queda por confirmar, sin reemplazar lo declarado (I-PRE-4).
5. ESC-CUM-10: **Given** cualquier resultado, **Then** no existe un estado "aprobado" ni "rechazado" (I-PRE-1, RN-12).

### Edge Cases

- Un evento del catálogo llega con un tipo que CUM no audita: se ignora sin error. En E2 los eventos propios de la prevalidación (`PrevalidacionCompletada`, `PrevalidacionDegradada`) no se auditan, porque no cambian cantidades ni estados de otro contexto (research R2).
- El mismo evento llega dos veces por la entrega "al menos una vez" del *outbox*: un solo registro (I-AUD-2).
- Dos eventos se asientan a la vez: la cadena de huellas no se bifurca (cada registro tiene un único anterior).
- Falla el asiento de un evento: el evento queda pendiente en el *outbox* del emisor y se reintenta con el mismo `idEvento`, sin duplicarse. Eso lo prueban la Fase 0 y la deduplicación de CUM. ESC-CUM-17 (300 eventos durante la caída de la base de auditoría, recuperación en ≤ 5 min) sigue como objetivo de NFR-CUM-02 sin medir; además, con ADR-002 la auditoría y los emisores comparten la instancia de PostgreSQL, así que una caída de la base detiene también a los emisores.
- La IA devuelve un hallazgo normativo sin cita del corpus: se descarta y se cuenta en la traza (I-PRE-3). Sin corpus en la Entrega 2, todo hallazgo normativo de la IA se descarta.
- La IA está deshabilitada por configuración o no hay clave: modo `Reglas`, motivo `IADeshabilitada`, sin intentar la llamada.
- Un participante pide el expediente de una organización a la que no pertenece: acceso negado y auditado.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** (RF-CUM-01, RN-08, I-AUD-1..4): El sistema DEBE crear un registro de auditoría por cada evento de la lista de `domain.md` §5.1 que esté en la versión 1 del catálogo de eventos, con actor, fecha de ocurrencia, fecha de asiento, entidad y cambio.
- **FR-002** (RN-07, I-AUD-2): El sistema DEBE asentar como máximo un registro por identificador de evento, también ante entregas repetidas o concurrentes.
- **FR-003** (I-AUD-3): Cada registro DEBE llevar una huella que encadene con la del registro anterior; el primero usa una huella génesis fija. Los registros no se modifican ni se borran.
- **FR-004** (RF-CUM-02): El administrador DEBE poder consultar el expediente de un lote, una reserva o una organización; el donante y la receptora, solo el de las operaciones en que participan. Las consultas negadas DEBEN quedar auditadas.
- **FR-005** (RF-CUM-02, RN-08): La consulta del expediente DEBE indicar si la cadena de huellas está íntegra y, si no, el primer registro donde se rompe.
- **FR-006** (RF-CUM-05, I-PRE-2): La prevalidación DEBE ejecutar siempre R-PRE-1..4 de `domain.md` §4, en cualquier modo, comparando fechas como DON (hora de Colombia, al final del día).
- **FR-007** (RF-CUM-04, I-PRE-4): Con la IA disponible, la prevalidación DEBE añadir los hallazgos de la IA sobre el lote declarado: si el donante adjunta la imagen de la etiqueta, la IA extrae la fecha límite, su tipo y el producto, y los compara con lo declarado; sin imagen, solo corren las reglas y la prevalidación termina `Completada` en modo `Reglas`, sin degradación. Los datos extraídos quedan por confirmar y nunca reemplazan lo declarado.
- **FR-008** (RF-CUM-05, RN-09, I-PRE-5): Si la IA falla, excede el tiempo límite, devuelve una salida fuera de esquema o está deshabilitada, la prevalidación DEBE terminar `Degradada`, en modo `Reglas`, con el motivo, y el donante DEBE poder continuar.
- **FR-009** (I-PRE-1, RN-12): El resultado de la prevalidación NO DEBE tener estado "aprobado" ni "rechazado"; los hallazgos son consultivos y DON decide la publicación con sus propias invariantes.
- **FR-010** (I-PRE-3, NFR-CUM-03): Todo hallazgo de la IA que afirme un requisito normativo DEBE llevar una cita del corpus; si no la lleva, se descarta y se cuenta en la traza de la ejecución.
- **FR-011** (`domain.md` §5.2): Al terminar una prevalidación, el sistema DEBE emitir `PrevalidacionCompletada` (modo `IA`) o `PrevalidacionDegradada` (respaldo) según el catálogo de eventos.
- **FR-012**: Cada prevalidación DEBE guardar una traza con modelo, versión del *prompt*, latencia y hallazgos descartados, sin registrar la imagen ni datos personales en los logs.

### Key Entities

- **RegistroAuditoria** (`domain.md` §3.1): hecho asentado de otro contexto; referencia al evento de origen, actor, entidad, cambio y huellas.
- **Expediente**: vista de lectura, no agregado: los registros de una entidad en orden cronológico más el resultado de verificar la cadena.
- **Prevalidacion** (`domain.md` §3.3): solicitud del donante sobre un lote declarado, con modo, estado, motivo de degradación, datos extraídos, hallazgos y traza.
- **Hallazgo**: comprobación con código, origen (`Regla` o `IA`), severidad (`IncumpleRegla`, `Advertencia`, `Informativo`), mensaje y `regla` opcional (la RN que lo respalda).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: En la prueba de punta a punta, el 100 % de las operaciones del flujo (verificación, publicación, reserva, recogida, recepción) aparece en el expediente del lote, cada una una sola vez. Depende de la prueba de punta a punta del grupo; en CUM se probó con eventos publicados contra el contexto (T033).
- **SC-002**: Al reenviar cualquier evento ya asentado, el número de registros no cambia (0 duplicados en la prueba de reentrega).
- **SC-003**: Al alterar cualquier registro asentado, la consulta del expediente lo detecta en el 100 % de los casos de prueba.
- **SC-004**: Con la IA caída o sin clave, el donante recibe la prevalidación por reglas en menos de 1 s y puede publicar; con la IA lenta, la respuesta llega dentro de los 21 s del límite de RF-CUM-05. En E2 las pruebas solo verifican el corte a los 20 s con un proveedor simulado; los tiempos de punta a punta son objetivos sin medir y, si se miden, se reportan con su entorno.
- **SC-005**: 0 resultados de prevalidación con estado "aprobado" o "rechazado" en todas las pruebas.
- **SC-006**: Los escenarios ESC-CUM de los relatos incluidos tienen una prueba automática que pasa, conservando su etiqueta.

## Assumptions

- **Alcance E2** (`docs/plan/plan-entrega-2.md`): auditoría, expediente y prevalidación. Quedan fuera el soporte de donación (RF-CUM-03, con sus ESC-CUM-05 a 07, 19 a 29 y 31), los indicadores (RF-CUM-06, ESC-CUM-13), la anulación y reemisión (RF-CUM-07) y el RAG con su corpus y el MCP (ADR-004, Entrega 3). RF-CUM-03 y RF-CUM-06 son MVP en E1 y no tienen prueba en E2: se declaran fuera del alcance de esta entrega, como pide el principio I de la constitución (v1.1.0, "cada RF MVP incluido en la entrega"). Por eso, en E2 ningún hallazgo normativo de la IA puede citar el corpus y FR-010 los descarta todos.
- Los eventos llegan por el bus y el *outbox* de la Fase 0 (`docs/architecture/contratos-frontera.md`), con el catálogo de `shared/contratos/eventos.py`; CUM no lee tablas de otros contextos (ADR-001, ADR-002).
- El actor de la consulta y su rol los da el puerto de autorización de IAM (en E2, su *fake* hasta la integración).
- R-PRE-2 consulta las categorías admitidas (CAT-01 a CAT-06) a DON; mientras DON no exponga el puerto, se usa una lista fija igual a la de DON, marcada como provisional.
- El proveedor de IA es Gemini Flash detrás de un puerto (ADR-004), con tiempo límite de 20 s; las pruebas usan un proveedor simulado y no requieren clave.
- Los objetivos de NFR-CUM-01 y NFR-CUM-02 siguen siendo objetivos: si se miden, se reporta como medición de laboratorio con el entorno común de `requirements.md`. En E2 no hay medición de ESC-CUM-15 (latencia bajo carga) ni de ESC-CUM-17 (recuperación de la auditoría); solo ESC-CUM-16 (cortocircuito) tiene prueba automática.
- La huella génesis y el contenido canónico del registro se fijan en el plan técnico.

## Clarifications

### Session 2026-12-06

- Q: ¿El soporte de donación (RF-CUM-03) entra en el prototipo de la Entrega 2? → A: No, queda para la Entrega 3; E2 cumple el MVP del plan (auditoría, expediente y prevalidación).
- Q: Sin RAG ni MCP, ¿qué hace la IA en la prevalidación? → A: Extrae de la imagen de la etiqueta la fecha límite, su tipo y el producto, y los compara con lo declarado (ESC-CUM-08); sin imagen, solo reglas.
