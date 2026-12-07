# Bitácora de Prompt Engineering de RES

### PL-RES-01 — Inspección del repositorio

- **Fecha / autor / herramienta y modelo:** 29 de noviembre de 2026 COT / José / Codex GPT-6.
- **Objetivo:** comprobar el acceso al repositorio y localizar los documentos de E1.
- **Técnica aplicada y por qué:** contexto del repositorio mediante URL, para anclar la respuesta en archivos del equipo.
- **Prompt inicial:** «procedamos».
- **Respuesta obtenida:** se confirmó el acceso a GitHub, se identificó el alcance de RES en main y se creó la carpeta de contexto.
- **Qué quedó ambiguo:** la respuesta terminó con la revisión de la rama y la escritura de la especificación pendientes.
- **Prompt refinado:** «pudiste entrar al repositorio entonces? debemos desarrollar nuestra parte».
- **Resultado y verificación:** se listaron las ramas y se contrastó la propuesta con el enunciado transcrito, el plan y el README de RES. La rama prevista de RES no apareció y se prepararon los artefactos de la primera entrega.
- **Artefactos afectados:** domain.md, requirements.md, scenarios.feature, diagramas y traceability.csv.

### PL-RES-02 — Validación de RN-01

- **Fecha / autor / herramienta y modelo:** 29 de noviembre de 2026 COT / José / Codex GPT-6.
- **Objetivo y técnica:** validación basada en un caso de regresión controlado para comprobar que la cobertura negativa de RN-01 sobrevive al cambio de la regla.
- **Entrada inicial:** «Valida la cobertura de RN-01 en RF-RES-01 con la versión de prueba que conserva el caso de reserva aceptada y elimina el caso de receptora sin verificación».
- **Resultado esperado:** detectar la pérdida de cobertura negativa aunque sobreviva la etiqueta de RN-01 en el caso positivo.
- **Entrada refinada:** «Exige un caso donde IAM indique verificación no vigente y se compruebe que la reserva se rechaza sin cambiar las 40 unidades disponibles».
- **Artefactos afectados:** RF-RES-01, scenarios.feature y evidencia de bdd-validator.

- **Respuesta observada y ambigüedad:** la variante conservó la etiqueta RN-01 y dejó de comprobar el rechazo. El control encontró además el criterio que apuntaba a un escenario ausente.
- **Resultado válido:** al restituir el escenario, la revisión estática registró 16 escenarios y cero hallazgos. Véase la evidencia de la Skill.

### PL-RES-03 — Recogida parcial declarada por el donante

- **Fecha / autor / herramienta y modelo:** 29 de noviembre de 2026 COT / José / Codex GPT-6.
- **Técnica y objetivo:** revisión del borrador con un ejemplo concreto aportado por José para comprobar si la recogida podía ser parcial.
- **Propuesta inicial:** la cantidad recogida coincidía con la asignada. La recepción podía registrar diferencias.
- **Hallazgo de José:** «Si resulta que el comercio tiene 10 panes en lugar de 30, pues sería un faltante parcial».
- **Refinamiento conversado:** José confirmó que el donante es quien conoce cuánto entrega y puede declararlo al usar el código. La fundación conserva su confirmación posterior.
- **Resultado:** se incorporó el escenario de 30 panes reservados y 10 entregados en RF-RES-04. El ajuste de inventario queda pendiente de acuerdo con su módulo.
- **Artefactos:** domain.md, requirements.md, scenarios.feature y traceability.csv.

### PL-RES-04 — Alineación con la auditoría de trazabilidad

- **Fecha / autor / herramienta y modelo:** 29 de noviembre de 2026 COT / José / Codex GPT-6.
- **Técnica y objetivo:** revisión con restricciones del equipo y comprobación mediante el auditor de la matriz de trazabilidad.
- **Entrada inicial:** José compartió la revisión de David, que pedía IDs estables, comprobar la matriz y enviar costo de transporte y aceptación del aviso en RecepcionConfirmada.
- **Hallazgo:** los escenarios se referenciaban por título. El aviso se mostraba, pero la aceptación y el costo no estaban definidos como datos de la confirmación.
- **Refinamiento autorizado:** «vale avancemos», después de revisar con José los cambios pendientes.
- **Resultado:** 7 requisitos, 18 escenarios y 7 filas del módulo, con 0 errores en rtm-auditor. Los 13 avisos corresponden a otros contextos sin especificación en esta rama, reglas globales y la matriz consolidada.

### PL-RES-05 - Documentación posterior a la implementación de RES

- **Fecha / herramienta y modelo:** 7 de diciembre de 2026 COT / ChatGPT Work, Codex GPT-6.
- **Solicitud:** «Realicemos la parte pendiente que mencionas», referida al modelo físico y la especificación E2 de RES.
- **Hallazgo y corrección:** el modelo previo describía recogida y confirmación como tablas separadas. La migración crea solo `res.reserva` y `res.reintento`. Se ajustaron el modelo y el diagrama y se enlazaron los requisitos y escenarios de E1 con la evidencia existente.
- **Verificación:** 17 pruebas de RES aprobadas y una omitida por falta de PostgreSQL en la copia de trabajo basada en `28d96be`. Pendientes de integración y medición en [tareas E2](../../../specs/003-reservations-logistics/tasks.md).
