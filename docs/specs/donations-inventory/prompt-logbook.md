# Bitácora de Prompt Engineering — Donaciones e inventario (`DON`)

Responsable: **Kelly** · Revisor: **Jose** · Estado: borrador para revisión (29-nov-2026)

Plantilla base: `../prompt-logbook.md`. Cada entrada corresponde a una tarea de `docs/plan/plan-entrega-1.md` (K-01 a K-06). El **objetivo**, la **técnica** y el **prompt inicial** quedan fijados de antemano; los campos **Respuesta obtenida**, **Qué falló o quedó ambiguo**, **Prompt refinado**, **Resultado válido y cómo se verificó** y **Artefactos afectados** se completan al ejecutar cada prompt, en el momento en que se trabaja (no reconstruidos después). Si una entrada necesita más de una vuelta de refinamiento, repite los últimos tres campos tantas veces como iteraciones reales haya.

## PL-DON-01 — Reglas de donaciones (K-01)

- **Fecha / autor / herramienta y modelo:** _(completar)_
- **Objetivo:** identificar qué reglas de negocio (`RN-NN`) de `docs/plan/propuesta.md` §7 y `docs/research/normativa.md` aplican a la publicación, vencimiento y categorías de un lote en DON.
- **Técnica aplicada y por qué:** rol con restricciones + *Chain-of-Thought* corto, con fuentes cerradas. El riesgo principal es alucinar normativa colombiana; forzar "cita primero, razona después" sobre fuentes ya verificadas por el equipo permite auditar cada regla antes de aceptarla, en vez de confiar en el conocimiento general del modelo.
- **Prompt inicial:**
  > Actúas como analista de reglas de negocio del contexto DON (Donaciones e inventario) de RescateAlimentos Colombia. Usa únicamente estas fuentes: `docs/research/normativa.md` y `docs/plan/propuesta.md` §7. No uses otro conocimiento externo sobre normativa colombiana. Para cada regla que afecte la publicación, el vencimiento o las categorías admitidas de un lote: (1) cita la fuente exacta (norma, artículo o archivo); (2) razona en un paso qué obligación o restricción impone sobre DON; (3) si la regla ya existe (RN-01, RN-03, RN-10), no la reformules, indica solo cómo aplica a DON; (4) si no encuentras fuente para una regla que propones, márcala `[POR VERIFICAR]` en vez de inventarla.
- **Respuesta obtenida:** _(pegar extracto relevante)_
- **Qué falló o quedó ambiguo:** _(completar)_
- **Prompt refinado:** _(completar si hubo una segunda vuelta)_
- **Resultado válido y cómo se verificó:** _(contra qué se comparó: normativa.md, propuesta.md §7, revisión cruzada)_
- **Artefactos afectados:** `domain.md` (invariantes), `requirements.md` (reglas enlazadas)

## PL-DON-02 — Modelo de dominio: alimentos, lotes e inventario (K-02)

- **Fecha / autor / herramienta y modelo:** _(completar)_
- **Objetivo:** modelar el agregado `Lote` (y entidades/VOs asociados) de DON siguiendo la misma forma de `domain.md` que ya usan CUM y RES.
- **Técnica aplicada y por qué:** *Few-Shot* con los `domain.md` reales de CUM (`feature/compliance-traceability`) y RES (`feature/reservations-logistics`) como ejemplo de formato, más rol con restricciones (DDD, arquitectura hexagonal). Ya existen dos ejemplos reales del mismo equipo con la estructura exacta esperada; usarlos como ejemplo evita que la IA invente una estructura distinta a la del resto del proyecto.
- **Prompt inicial:**
  > Actúas como modelador DDD para el contexto DON, arquitectura hexagonal. Te doy como ejemplo de formato (no de contenido) el `domain.md` de CUM y el de RES de este mismo repositorio [pegar contenido o rutas]. Sigue exactamente su misma estructura de secciones (propósito y límites, lenguaje ubicuo adicional, agregados con invariantes, contratos con otros contextos). Modela el agregado `Lote` con `Cantidad` (valor+unidad), plazo de aprovechamiento y condiciones de conservación. Antes de proponer cualquier invariante, indica qué regla de negocio (`RN-NN`) lo respalda; si no hay ninguna, dilo explícitamente en vez de inventar una.
- **Respuesta obtenida:** _(pegar extracto relevante)_
- **Qué falló o quedó ambiguo:** _(completar)_
- **Prompt refinado:** _(completar)_
- **Resultado válido y cómo se verificó:** _(completar)_
- **Artefactos afectados:** `domain.md`

## PL-DON-03 — Estados y transiciones del lote (K-03)

- **Fecha / autor / herramienta y modelo:** _(completar)_
- **Objetivo:** definir la máquina de estados del agregado `Lote`, incluidos los casos borde de concurrencia y el contrato pendiente con RES sobre unidades no entregadas.
- **Técnica aplicada y por qué:** *Extended Thinking* / *Chain-of-Thought* profundo en casos borde. El enunciado oficial sugiere explícitamente este modo para "casos borde complejos"; aquí el borde relevante es la concurrencia sobre el mismo lote y la decisión todavía abierta con RES (`docs/plan/...` plan de ejecución, sección 2).
- **Prompt inicial:**
  > Piensa paso a paso y de forma extendida sobre la máquina de estados del agregado `Lote` de DON. Antes de dar la tabla de transiciones, enumera explícitamente los casos borde: dos reservas concurrentes sobre el mismo lote, expiración de una reserva, y qué pasa con la cantidad no entregada en una recogida parcial (contrato pendiente con RES, ver `docs/specs/reservations-logistics/domain.md` de la rama `feature/reservations-logistics`). Para cada caso, da estado antes → evento → estado después → invariante que lo protege, y señala cualquier caso que dependa de una decisión del equipo todavía no tomada.
- **Respuesta obtenida:** _(pegar extracto relevante)_
- **Qué falló o quedó ambiguo:** _(completar)_
- **Prompt refinado:** _(completar)_
- **Resultado válido y cómo se verificó:** _(completar; idealmente confirmado con Jose por el contrato compartido)_
- **Artefactos afectados:** `domain.md` (estados), posible precisión de RN-04/RN-07

## PL-DON-04 — Requisitos SDD y escenarios BDD (K-04)

- **Fecha / autor / herramienta y modelo:** _(completar)_
- **Objetivo:** redactar RF-DON/NFR-DON y sus escenarios Gherkin con el mismo formato que RES y CUM.
- **Técnica aplicada y por qué:** *Few-Shot* con `requirements.md` y `scenarios.feature` de RES y CUM, más rol con restricciones que exige NFR cuantitativos. El formato RF/NFR y el estilo de Gherkin en español con etiquetas `@RF-/@RN-` ya está fijado por el equipo; copiar el patrón evita reinventar el formato y perder tiempo en iteraciones de forma en vez de contenido.
- **Prompt inicial:**
  > Actúas como especificador SDD/BDD para DON. Te doy como ejemplo de formato el `requirements.md` y el `scenarios.feature` de RES y de CUM [pegar o referenciar]. Sigue la misma estructura (tabla resumen + sección por requisito con enunciado, justificación, reglas, prioridad `MVP`/`Posterior`, criterios de aceptación) y el mismo estilo de Gherkin en español con etiquetas `@RF-DON-NN` y `@RN-NN`. Cada NFR debe llevar P95/P99 en ms, RPS, disponibilidad en % y tolerancia a fallos como **objetivo propuesto**, nunca como medición real; indica entorno, carga y método de medición como en `NFR-RES-01`/`NFR-RES-02`.
- **Respuesta obtenida:** _(pegar extracto relevante)_
- **Qué falló o quedó ambiguo:** _(completar)_
- **Prompt refinado:** _(completar)_
- **Resultado válido y cómo se verificó:** _(completar)_
- **Artefactos afectados:** `requirements.md`, `scenarios.feature`

## PL-DON-05 — Diagramas Mermaid y RTM del módulo (K-05)

- **Fecha / autor / herramienta y modelo:** _(completar)_
- **Objetivo:** generar el diagrama de dominio y el de proceso de DON, y `traceability.csv`, sin desviarse del `domain.md` ya validado.
- **Técnica aplicada y por qué:** rol con restricciones, pidiendo el diagrama como *transformación* del `domain.md` ya acordado (no como generación libre). Esto evita que el diagrama contradiga el modelo ya validado por inventar entidades o relaciones nuevas.
- **Prompt inicial:**
  > A partir únicamente de mi `domain.md` ya validado de DON (pégalo), genera el diagrama Mermaid de dominio (agregados y relaciones) y el de proceso (publicar → comprometer/consumir/liberar inventario). No agregues entidades, atributos o transiciones que no estén en el `domain.md`; si crees que falta algo, dilo en vez de inventarlo. Luego genera `traceability.csv` con las mismas columnas de `docs/specs/rtm.csv`, con todos los `RF-DON-NN`/`NFR-DON-NN` de `requirements.md` enlazados a sus escenarios `ESC-DON-NN`.
- **Respuesta obtenida:** _(pegar extracto relevante)_
- **Qué falló o quedó ambiguo:** _(completar)_
- **Prompt refinado:** _(completar)_
- **Resultado válido y cómo se verificó:** _(completar)_
- **Artefactos afectados:** `*.mmd`, `traceability.csv`

## PL-DON-06 — Skill `spec-writer` y evidencia (K-06)

- **Fecha / autor / herramienta y modelo:** _(completar)_
- **Objetivo:** definir la Skill `spec-writer` (`.opencode/skills/spec-writer/SKILL.md`) y validarla con un cambio real: el ajuste de unidades no entregadas en una recogida parcial/cancelación/expiración (contrato pendiente con RES).
- **Técnica aplicada y por qué:** rol con restricciones estricto (es una Skill operativa, no prosa libre) + *Chain-of-Thought* para que explique su razonamiento al decidir qué cambia y qué no. Esto facilita detectar si la Skill inventa una regla o rompe un ID existente al aplicarla al caso real, que es justamente lo que pide evidenciar el enunciado.
- **Prompt inicial:**
  > Vas a definir la Skill `spec-writer` de este repositorio (`.opencode/skills/spec-writer/SKILL.md`), siguiendo la forma de `bdd-validator` y `rtm-auditor` (te los paso como ejemplo). Su contrato: recibe un informe de impacto + los `requirements.md`/`.feature` afectados, y devuelve los RF/NFR y escenarios actualizados **conservando los IDs existentes**; lo nuevo recibe el ID siguiente. Luego, aplícala al caso real: "al cancelar/expirar/recoger parcialmente una reserva, la cantidad no entregada regresa al catálogo solo si el lote sigue siendo elegible" sobre mi `RF-DON-02` base. Explica tu razonamiento paso a paso al decidir qué cambia y qué no, para poder auditar si inventaste una regla o rompiste un ID.
- **Respuesta obtenida:** _(pegar extracto relevante)_
- **Qué falló o quedó ambiguo:** _(completar: ¿inventó una regla? ¿rompió un ID? ¿dejó un escenario sin cobertura?)_
- **Prompt refinado:** _(completar)_
- **Resultado válido y cómo se verificó:** _(completar)_
- **Artefactos afectados:** `.opencode/skills/spec-writer/SKILL.md`, `.opencode/skills/spec-writer/evidence/caso-1.md`, `.opencode/skills/spec-writer/evidence/correcciones.md`, `requirements.md` (RF-DON-02)
