# Bitácora de Prompt Engineering — CUM

Responsable: David. Plantilla: `../prompt-logbook.md`.

### PL-CUM-01 — Verificación normativa de la donación de alimentos

- **Fecha / autor / herramienta y modelo:** 2026-11-29 / David / Claude Code (Claude Opus 5.5) con búsqueda web
- **Objetivo:** obtener las obligaciones legales vigentes sobre la donación de alimentos en Colombia para derivar reglas de negocio de CUM y sostener el argumento de originalidad.
- **Técnica aplicada y por qué:** primero búsqueda web con resumen del asistente; después **verificación contra la fuente primaria**, pidiendo citas textuales del normograma oficial con número de artículo y separando cita de resumen. En normativa, un resumen sin cita no es verificable.
- **Prompt inicial:** "Ley 2536 de 2025 donación de alimentos qué establece bancos de alimentos plataforma reporte"
- **Respuesta obtenida:** el resumen afirmó que la Ley 2536 de 2025 "deroga partes de la Ley 2380 de 2024: ya no estará prohibido donar alimentos que se encuentren vencidos, siempre y cuando estos sigan siendo seguros y aptos para el consumo humano". También citó multas "por destruir alimentos en buen estado", tomadas de notas de prensa.
- **Qué falló o quedó ambiguo:** la afirmación sobre alimentos vencidos venía de resúmenes secundarios, no del texto de la ley. Si se hubiera aceptado, RN-03 ("no publicar alimentos vencidos") habría parecido contraria a la ley.
- **Prompt refinado:** "Lee el texto oficial en el normograma (INVIMA/DIAN) de la Ley 1990 de 2019, la Ley 2380 de 2024 y la Ley 2536 de 2025 y reporta citas textuales con número de artículo sobre: art. 8 completo, requisitos de alimentos donados, certificados, sanciones, y cualquier norma sobre donar alimentos vencidos o reportar donaciones. Marca claramente qué es cita y qué es resumen."
- **Resultado válido y cómo se verificó:** según el texto oficial, **ninguna** de las tres leyes regula la donación de alimentos vencidos. La Ley 1990 art. 8 num. 2 solo dice "preferentemente cinco (5) días antes de la fecha de vencimiento". Las multas existen (Ley 1990 art. 17, modificado por la Ley 2536 art. 8) por incumplir los arts. 8 y 10, no como una sanción separada. Se verificó leyendo las tres normas en los normogramas oficiales.
- **Artefactos afectados:** `docs/research/normativa.md`; RN-03 (reclasificada como decisión de producto), RN-01 (precisada), RN-10, RN-11 y RN-12 (nuevas) en `docs/plan/propuesta.md` §7.

### PL-CUM-02 — Supuesto de originalidad

- **Fecha / autor / herramienta y modelo:** 2026-11-29 / David / Claude Code (Claude Opus 5.5) con búsqueda web
- **Objetivo:** comprobar si existe una solución equivalente en Colombia (enunciado §2.a).
- **Técnica aplicada y por qué:** búsqueda abierta de alternativas y luego búsqueda dirigida al modelo de negocio de la más cercana. Para demostrar que no hay una alternativa *equivalente* hay que entender cómo funciona la que más se parece.
- **Prompt inicial:** "plataforma app donación excedentes alimentos Colombia rescate de alimentos"
- **Respuesta obtenida:** EatCloud (donación con IA y trazabilidad, aliada de ABACO), Cheaf (venta con descuento) y un trabajo de grado de la UNAD.
- **Qué falló o quedó ambiguo:** la propuesta inicial suponía que la diferenciación era "donación + reservas + trazabilidad". EatCloud ya cubre gran parte de eso, así que el argumento original no se sostenía.
- **Prompt refinado:** "EatCloud Colombia cómo funciona modelo de negocio costo empresas donantes fundaciones plataforma"
- **Resultado válido y cómo se verificó:** EatCloud es comercial (licencia por punto de donación y cobro por analítica, según Forbes y El Colombiano). La diferenciación se reformuló: libre acceso + cumplimiento normativo incorporado + donantes pequeños + reservas parciales. Quedan ítems `[POR VERIFICAR]` en el sitio oficial de EatCloud.
- **Corrección posterior (30-nov, PL-IAM-04):** la conclusión «EatCloud es comercial» era errónea. Salía de notas de prensa, no de la fuente oficial: la página de precios de EatCloud publica un plan Free de $0 (3 donaciones al mes) y una convocatoria abierta a tiendas y hogares. Lo encontró Yeiner al verificar contra la fuente primaria. **Lección:** en PL-CUM-01 se exigió fuente primaria para la normativa, pero no para el competidor; el mismo control debió aplicarse a los dos. La diferenciación se replantea como no equivalencia documentada (`docs/research/originalidad.md`).
- **Artefactos afectados:** `docs/research/originalidad.md`; `docs/plan/propuesta.md` §10.

### PL-CUM-03 — Especificación del contexto CUM y auditoría con rtm-auditor

- **Fecha / autor / herramienta y modelo:** 2026-11-29 / David / Claude Code (Claude Opus 5.5)
- **Objetivo:** redactar el modelo de dominio, los RF/NFR, los escenarios Gherkin, los diagramas y la RTM de CUM (D-02 a D-05), y validar su consistencia con la Skill `rtm-auditor` (D-06).
- **Técnica aplicada y por qué:** rol con restricciones. El asistente trabaja con `AGENTS.md` (convenciones de IDs, NFR cuantitativos, IA consultiva, `[PENDIENTE]` en lugar de cerrar decisiones ajenas), `docs/plan/propuesta.md` §7 y `docs/research/normativa.md` como contexto obligatorio. La salida se verifica con una herramienta determinista (`audit_rtm.py`) en vez de pedirle al mismo modelo que se autoevalúe.
- **Prompt inicial:** "Podemos iniciar con nuestra parte del entregable?" (con el plan `docs/plan/plan-entrega-1.md`, tareas D-02 a D-06, y las reglas del repositorio en contexto).
- **Respuesta obtenida:** `domain.md` (4 agregados, lenguaje ubicuo, invariantes, eventos, herramientas MCP de solo lectura), `requirements.md` (7 RF y 3 NFR), `scenarios.feature` (18 escenarios), 2 diagramas Mermaid y `traceability.csv`.
- **Qué falló o quedó ambiguo:**
  1. La auditoría encontró dos requisitos que declaraban una regla sin escenario que la verificara: RF-CUM-05/RN-10 y RF-CUM-07/RN-11 (`.opencode/skills/rtm-auditor/evidence/caso-1.md`). En RF-CUM-05 el escenario usaba un lote a 8 días del vencimiento, así que no podía comprobar RN-10.
  2. ESC-CUM-03 afirmaba que una consulta rechazada queda auditada, pero RF-CUM-02 no lo pedía: el escenario exigía más que el requisito.
- **Prompt refinado:** no hubo un segundo prompt. El reporte del script sirvió de retroalimentación y el asistente corrigió los escenarios; el defecto 2 lo encontró en la revisión del borrador.
- **Resultado válido y cómo se verificó:** ESC-CUM-11 usa un vencimiento a 2 días y verifica R-PRE-3/RN-10; ESC-CUM-14 lleva `@RN-11`; RF-CUM-02 incluye el registro de consultas rechazadas. Nueva ejecución de `audit_rtm.py`: 0 errores, sin avisos de cobertura en CUM. La revisión cruzada de Yeiner encontró después tres defectos de significado que el script no detecta (PL-CUM-06).
- **Artefactos afectados:** `docs/specs/compliance-traceability/{domain.md, requirements.md, scenarios.feature, domain-model.mmd, process-prevalidation.mmd, traceability.csv}`; ESC-CUM-11, ESC-CUM-14, RF-CUM-02.

### PL-CUM-04 — Escenarios de datos inválidos en el soporte (Few-Shot)

- **Fecha / autor / herramienta y modelo:** 2026-11-29 / David / Claude Code; modelo consultado: subagente sin contexto previo (Claude Opus 5.5)
- **Objetivo:** escenarios Gherkin de RF-CUM-03 para cuando `RecepcionConfirmada` llega con datos que violan los invariantes del soporte.
- **Técnica aplicada y por qué:** **Few-Shot** con dos escenarios reales (ESC-CUM-05 y ESC-CUM-07) como ejemplos, para fijar el estilo, el nivel de detalle y el formato de etiquetas sin describirlos en prosa. En la segunda vuelta se sumó **rol con restricciones**: semántica de evento, invariantes y reglas explícitas.
- **Prompt inicial:** los dos ejemplos y "Tarea: escribe escenarios para RF-CUM-03 cuando el evento "RecepcionConfirmada" llega con datos inválidos." (texto literal completo en `prompts/PL-CUM-04-few-shot.md`).
- **Respuesta obtenida:** 7 escenarios del tipo "CUM rechaza el evento con el motivo …", numerados ESC-CUM-08 a 14 y sin etiquetas `@RN`.
- **Qué falló o quedó ambiguo:**
  1. Los IDs colisionaban con escenarios existentes.
  2. Faltaban las etiquetas RN: el prompt no daba las reglas.
  3. **Error semántico:** trató un evento de dominio (un hecho ya ocurrido en RES) como un comando rechazable.
  4. Trató 0 unidades recibidas como inválido, aunque puede ser una pérdida total.
  5. Omitió recibidas < entregadas sin novedad.

  Los ejemplos transmitieron bien el estilo, pero no el dominio.
- **Prompt refinado:** se añadieron la semántica de evento ("CUM no puede rechazarlo… registra anomalía… bandeja de revisión"), los invariantes I-SOP-1, 2, 3 y 5 con sus reglas, la definición de pérdida total, el ID inicial `@ESC-CUM-25` y la petición de listar los supuestos (texto literal en `prompts/`).
- **Resultado válido y cómo se verificó:** 6 escenarios correctos, integrados como ESC-CUM-19 a 24. La respuesta reveló dos problemas de la **especificación**, no del modelo:
  1. El costo ≥ 0 no era un invariante explícito. El modelo lo notó porque la lista del prompt saltaba de I-SOP-3 a I-SOP-5. Se agregó I-SOP-6.
  2. RN-11 ("cada entrega cerrada genera un soporte") no contempla la pérdida total. Queda como `[PENDIENTE]` para validar con el equipo.

  Verificación contra `domain.md` §3.2 y con `rtm-auditor` (0 errores).
- **Artefactos afectados:** `scenarios.feature` (ESC-CUM-19 a 24), `domain.md` (lenguaje ubicuo: anomalía, bandeja de revisión, pérdida total; I-SOP-5, I-SOP-6), RF-CUM-03, `traceability.csv`.

### PL-CUM-05 — Concurrencia en la emisión del soporte (prompt directo vs. Chain-of-Thought)

- **Fecha / autor / herramienta y modelo:** 2026-11-29 / David / Claude Code; modelo consultado: subagente sin contexto previo (Claude Opus 5.5), uno nuevo por prompt
- **Objetivo:** escenarios que garanticen un solo soporte por entrega y consecutivos únicos con una cola "al menos una vez" y 2 instancias del consumidor.
- **Técnica aplicada y por qué:** **Chain-of-Thought** en 3 pasos (enumerar secuencias, decidir el estado correcto y su mecanismo, agrupar o descartar) antes de escribir Gherkin. En concurrencia, los defectos están en las secuencias que nadie enumeró, así que se comparó contra un prompt directo como línea base.
- **Prompt inicial:** línea base directa: "Escribe en Gherkin (español) el escenario que verifica que no se duplican soportes cuando llegan dos "RecepcionConfirmada" de la misma entrega al mismo tiempo." (literal en `prompts/PL-CUM-05-chain-of-thought.md`).
- **Respuesta obtenida:** 1 escenario, con buenas notas de implementación (barrera para forzar la simultaneidad, restricción única).
- **Qué falló o quedó ambiguo:**
  - No consideró la caída del consumidor antes de confirmar, la unicidad del consecutivo ni la confirmación tras una anulación.
  - No puso etiquetas.
  - Inventó el nombre del evento "SoporteEmitido", que no es del lenguaje ubicuo.
- **Prompt refinado:** rol de especialista en sistemas distribuidos, el contexto del agregado, las convenciones y la instrucción "Razona paso a paso antes de escribir" con los 3 pasos y los casos mínimos a considerar (literal en `prompts/`).
- **Resultado válido y cómo se verificó:**
  - 9 secuencias analizadas y 5 escenarios: mismo evento dos veces, eventos distintos de la misma entrega, caída antes de confirmar, consecutivos concurrentes y confirmación tras anulación.
  - Propuso un mecanismo verificable (bandeja de entrada, índices únicos, contador bloqueado, *outbox*).
  - Planteó dos decisiones abiertas: huecos en el consecutivo y año del consecutivo.
  - **Contradicción detectada entre iteraciones:** este resultado trataba un segundo evento de la misma entrega como duplicado silencioso, y PL-CUM-04 como anomalía. Se resolvió por los datos: idénticos → duplicado (ESC-CUM-26); distintos → anomalía (ESC-CUM-20).

  Integrados como ESC-CUM-25 a 29, con I-SOP-7 e I-SOP-8 nuevos; `rtm-auditor`: 0 errores.
- **Artefactos afectados:** `scenarios.feature` (ESC-CUM-25 a 29), `domain.md` (I-SOP-7, I-SOP-8, manejo de `RecepcionConfirmada`, decisión de idempotencia en dos niveles, pendientes del consecutivo), RF-CUM-03, `traceability.csv`.

### PL-CUM-06 — Corrección de CUM a partir de la revisión cruzada de Yeiner

- **Fecha / autor / herramienta y modelo:** 2026-11-30 / David / Claude Code (Claude Opus 5.5)
- **Objetivo:** decidir si los tres hallazgos de la revisión del PR de CUM eran defectos reales y corregirlos sin cambiar los IDs existentes.
- **Técnica aplicada y por qué:** **verificación contra fuentes del equipo** (*grounding*): pedir que cada hallazgo se contraste con los artefactos vigentes de DON, RES e IAM antes de aceptarlo, en lugar de aplicar la revisión de forma literal.
- **Prompt inicial:** "Revisemos nuevamente mi pr, tenemos comentarios, hacen sentido?"
- **Respuesta obtenida:** confirmó los tres hallazgos contra `donations-inventory/domain.md`: (1) R-PRE-3 advertía sobre cualquier fecha, mientras que DON no alerta las fechas `estimada` (I-LOT-10); (2) `lotesRescatados` contaba soportes, y con reservas parciales un lote tiene varios; (3) un *outbox* garantiza un evento lógico, no una única publicación física. Encontró además un evento nuevo de DON (`AlertaVencimientoEmitida`) sin consumidor en CUM.
- **Qué falló o quedó ambiguo:**
  - Los tres defectos venían de PL-CUM-03 y PL-CUM-05 y **no los detectó `rtm-auditor`**: IDs, etiquetas y matriz eran consistentes. Son defectos de significado entre contextos, no de estructura.
  - La primera respuesta no revisaba los contratos de IAM, que también afectan a CUM.
- **Prompt refinado:** "Revisa también el pr de Yeiner para hacer una ejecución más completa".
- **Resultado válido y cómo se verificó:**
  - Con IAM a la vista se agregaron `OrganizacionRechazada` (el rechazo también cambia el estado, RN-08) y la propuesta de foto versionada de la organización para el soporte, que queda `[PENDIENTE]` con Yeiner.
  - Cambios: R-PRE-1/3 con la fecha límite y su tipo; ESC-CUM-30 (fecha `estimada` sin advertencia); ESC-CUM-13 con dos soportes del mismo lote; ESC-CUM-25 a 27 reformulados sobre la bandeja de salida; ESC-CUM-31 (caída del publicador).
  - Verificado con `rtm-auditor` (0 errores, 31 escenarios) y con el parser `gherkin-official` (archivo válido). El cálculo de ESC-CUM-13 se comprobó a mano: 15 + 13,5 + 10 = 38,5 kg en 2 lotes distintos.
  - **Lección:** la auditoría estructural es necesaria pero no suficiente; la revisión cruzada humana encontró lo que el auditor no puede ver.
- **Artefactos afectados:** `domain.md` (§2, §3.3, §3.5, §4, §5, §7, §8), `requirements.md` (RF-CUM-03, 05, 06, NFR-CUM-03), `scenarios.feature` (ESC-CUM-08, 09, 11, 12, 13, 25, 26, 27, 30, 31), `traceability.csv`, `domain-model.mmd`.

### PL-CUM-07 — Implementación de CUM para la Entrega 2 con Spec Kit

- **Fecha / autor / herramienta y modelo:** 2026-12-06 / David / Claude Code (Claude Opus 5.5) con los comandos de Spec Kit instalados como skills (`/speckit-specify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-implement`)
- **Objetivo:** construir la parte de CUM del prototipo (auditoría, expediente y prevalidación) a partir de las specs de E1, sin *vibe coding*.
- **Técnica aplicada y por qué:** SDD con Spec Kit. Primero la spec, que referencia los RF de E1 sin copiarlos y lleva 2 preguntas de alcance resueltas por el humano (soporte para E3; IA sobre la imagen). Después el plan, con 9 decisiones justificadas y alternativas; luego 33 tareas ordenadas por relato, con una prueba por escenario. Cada paso deja un artefacto versionado que el siguiente usa como contexto, lo que reduce la pérdida de contexto entre sesiones.
- **Prompt inicial:** "/speckit-specify CUM para la Entrega 2: auditoría de los eventos de los demás contextos con cadena de huellas, expediente consultable de la donación y prevalidación consultiva de un lote con IA y respaldo de reglas. Referencia los RF-CUM de la Entrega 1 sin copiarlos."
- **Respuesta obtenida:** `specs/004-compliance-traceability/spec.md` con 4 relatos y 2 marcadores `[NEEDS CLARIFICATION]`; luego el plan, el modelo de datos, los contratos y las tareas; y la implementación con 63 pruebas.
- **Qué falló o quedó ambiguo:** ver `RH-CUM-01` y `RH-CUM-02` en `skills/revision-humana.md`: una prueba que fallaba por buscar palabras en mensajes, y un desvío entre el modelo de datos del plan y la tabla implementada.
- **Prompt refinado:** las correcciones de RH-CUM-01 y RH-CUM-02. Además, la decisión de diseño de R6, pedida explícitamente: que la IA solo extraiga datos con esquema y que el dominio genere los hallazgos, para que no haya afirmaciones normativas que alucinar.
- **Resultado válido y cómo se verificó:** 127 pruebas pasan con PostgreSQL (63 de CUM, 6 de integración), Ruff limpio, y la prueba de capas confirma que `domain/` y `application/` de CUM no cargan frameworks. El flujo reserva → *outbox* → auditoría → expediente se probó por HTTP con la app compartida.
- **Artefactos afectados:** `specs/004-compliance-traceability/*`, `src/rescate/compliance_traceability/*`, `tests/compliance_traceability/*`, `docs/architecture/openapi/compliance-traceability.json`.
- **Sesión exportada:** [docs/ai-sessions/cum/2026-12-06-al-07-implementacion-cum-y-adr-004-007.md](../../ai-sessions/cum/2026-12-06-al-07-implementacion-cum-y-adr-004-007.md) (sesión de Claude Code del 6 y 7 de diciembre; ver el índice en `docs/ai-sessions/cum/README.md`)

### PL-CUM-08 — ADR-004 (modelo de IA) y ADR-007 (observabilidad) en formato MADR

- **Fecha / autor / herramienta y modelo:** 2026-12-06 / David / Claude Code (Claude Opus 5.5)
- **Objetivo:** documentar las dos decisiones de arquitectura a cargo de David, con el mismo formato MADR que ADR-001, a partir del plan de la Entrega 2 y del código ya implementado.
- **Técnica aplicada y por qué:** prompt con plantilla (las cuatro secciones MADR, al menos dos opciones reales con ventajas y desventajas) más verificación contra el código: cada nombre de suceso, campo, prueba o archivo citado en la ADR se buscó en el repositorio antes de publicar. Una ADR que cita cosas que no existen no sirve como evidencia.
- **Prompt inicial:** "Redacta ADR-004 y ADR-007 en formato MADR, como ADR-001. ADR-004: Gemini Flash detrás de un puerto, con tiempo límite y respaldo de reglas; RAG y MCP en E3. ADR-007: logs JSON con requestId por petición, propagado a eventos y llamadas a la IA. Compara opciones reales y cita los NFR."
- **Respuesta obtenida:** las dos ADR. ADR-004 compara cuatro opciones (Gemini como extractor, un modelo local, un LLM que decide todo y solo reglas); ADR-007 compara tres (logs JSON con la biblioteca estándar, texto libre y OpenTelemetry).
- **Qué falló o quedó ambiguo:** la verificación contra el código encontró un suceso citado que solo existía en un docstring (`reserva_creada`), una referencia vaga a "RN de privacidad" y un hueco real en el *outbox* (RH-SHA-03). La revisión de Kelly encontró además el falso renombre del puerto (RH-CUM-03) y que ADR-007 enviaba a E3 una decisión que le corresponde a Jose en ADR-005. La de Yeiner encontró que ADR-004 daba NFR-CUM-01 por cumplido sin medirlo (RH-CUM-04).
- **Prompt refinado:** "Cita solo nombres que existan en el código o en las specs de E1, con su archivo. Si el plan y el código no coinciden, busca la definición en el dominio de E1 antes de explicar la diferencia. No cierres decisiones de otro dueño: márcalas como [PENDIENTE: acordar con …]. No des un NFR por cumplido sin una medición: separa lo probado de lo pendiente de medir."
- **Resultado válido y cómo se verificó:** las dos ADR corregidas; la prueba del *outbox* falló antes del arreglo y pasa después; `uv run pytest` da 65 pasan y 4 se omiten; Ruff limpio.
- **Artefactos afectados:** `docs/architecture/adr/ADR-004.md`, `docs/architecture/adr/ADR-007.md`, `docs/architecture/contratos-frontera.md`, `docs/plan/plan-entrega-2.md`, `src/rescate/shared/outbox.py`, `skills/revision-humana.md`.
- **Sesión exportada:** [docs/ai-sessions/cum/2026-12-06-al-07-implementacion-cum-y-adr-004-007.md](../../ai-sessions/cum/2026-12-06-al-07-implementacion-cum-y-adr-004-007.md) (sesión de Claude Code del 6 y 7 de diciembre; ver el índice en `docs/ai-sessions/cum/README.md`)

