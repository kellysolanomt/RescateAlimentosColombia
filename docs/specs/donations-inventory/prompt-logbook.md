# Bitácora de Prompt Engineering — Donaciones e inventario (`DON`)

Responsable: **Kelly** · Revisor: **Jose** · Estado: borrador para revisión (29-nov-2026)

Plantilla base: `../prompt-logbook.md`. Cada entrada corresponde a una tarea de `docs/plan/plan-entrega-1.md` (K-01 a K-06). El **objetivo**, la **técnica** y el **prompt inicial** quedan fijados de antemano; los campos **Respuesta obtenida**, **Qué falló o quedó ambiguo**, **Prompt refinado**, **Resultado válido y cómo se verificó** y **Artefactos afectados** se completan al ejecutar cada prompt, en el momento en que se trabaja (no reconstruidos después). Si una entrada necesita más de una vuelta de refinamiento, repite los últimos tres campos tantas veces como iteraciones reales haya.

## Pendientes con otros contextos

| ID | Para | Pendiente | Origen |
|---|---|---|---|
| P-DON-01 | **Yeiner (IAM)** | `[PENDIENTE: IAM]` **RN-01 es inconsistente.** `propuesta.md` §7 dice «solo organizaciones verificadas pueden **publicar** o reservar», pero solo define criterios de verificación para receptoras (ESAL, Ley 1990 art. 8 num. 2). `normativa.md` §2 la precisa como «solo **reservan y reciben**». Falta decidir si el **donante** debe estar verificado para publicar y, en ese caso, con qué criterio. DON necesita la respuesta para RF-DON-01 (publicar un lote). | PL-DON-01 |
| P-DON-02 | Equipo | `[PENDIENTE: equipo]` Si un lote cuya fecha de **duración mínima** («consumir preferentemente antes de», Res. 5109/2005 art. 3) ya pasó puede publicarse (`Posterior`). En el MVP se bloquea igual que el vencimiento (RN-03). | PL-DON-01, `docs/research/fechas-consumo.md` §4 |
| P-DON-03 | **David (CUM)** | `normativa.md` marca el rotulado como `[POR VERIFICAR]`. DON verificó la **Res. 5109 de 2005** (rotulado, tipos de fecha y productos exentos) en `docs/research/fechas-consumo.md` §3. Sirve para actualizar `normativa.md` y el corpus RAG de la prevalidación, por ejemplo para comparar la leyenda del rótulo con el tipo de fecha declarado. | PL-DON-01 |

## PL-DON-01 — Reglas de donaciones (K-01)

- **Fecha / autor / herramienta y modelo:** 29-nov-2026 COT / Kelly / Claude Code, Claude Opus 5.5
- **Objetivo:** identificar qué reglas de negocio (`RN-NN`) de `docs/plan/propuesta.md` §7 y `docs/research/normativa.md` aplican a la publicación, vencimiento y categorías de un lote en DON.
- **Técnica aplicada y por qué:** rol con restricciones + *Chain-of-Thought* corto, con fuentes cerradas. El riesgo principal es alucinar normativa colombiana; forzar "cita primero, razona después" sobre fuentes ya verificadas por el equipo permite auditar cada regla antes de aceptarla, en vez de confiar en el conocimiento general del modelo.
- **Prompt inicial:**
  > Actúas como analista de reglas de negocio del contexto DON (Donaciones e inventario) de RescateAlimentos Colombia. Usa únicamente estas fuentes: `docs/research/normativa.md` y `docs/plan/propuesta.md` §7. No uses otro conocimiento externo sobre normativa colombiana. Para cada regla que afecte la publicación, el vencimiento o las categorías admitidas de un lote: (1) cita la fuente exacta (norma, artículo o archivo); (2) razona en un paso qué obligación o restricción impone sobre DON; (3) si la regla ya existe (RN-01, RN-03, RN-10), no la reformules, indica solo cómo aplica a DON; (4) si no encuentras fuente para una regla que propones, márcala `[POR VERIFICAR]` en vez de inventarla.
- **Respuesta obtenida (extracto):**
  - *Reglas existentes que aplican a DON:*
    - RN-03: invariante duro al publicar (vencido o categoría no admitida → rechazo). Es decisión de producto, no prohibición legal.
    - RN-10: alerta preferente que no bloquea la publicación (Ley 1990 art. 8 num. 2).
    - RN-04: al expirar una reserva se vuelve a evaluar la elegibilidad del lote.
    - RN-05: los plazos y condiciones son datos del lote.
    - RN-12: las condiciones de conservación son declaradas por el donante, no certificadas.
    - RN-09: la publicación no depende de la prevalidación con IA.
    - RN-02, RN-07 y RN-08: aplican al inventario.
  - *Candidatas:*
    - RN-13: el donante declara que el alimento es apto para consumo humano (Ley 1990 art. 8 num. 2).
    - Datos de rotulado obligatorios: `[POR VERIFICAR]` (Res. 2674/2013).
    - Categorías aceptadas por cada receptora: `[POR VERIFICAR]` (Ley 2380 art. 5).
  - *Ambigüedades:* las cuatro de la lista siguiente.
- **Qué falló o quedó ambiguo:**
  1. **RN-01 es inconsistente entre fuentes.** Una fuente dice «publicar o reservar»; la otra, «reservar y recibir». No se sabe si el donante debe estar verificado para publicar. → *Decisión de Kelly:* se marca para Yeiner (IAM) como **P-DON-01** (ver «Pendientes con otros contextos»). DON no lo resuelve por su cuenta.
  2. **RN-10 admite dos lecturas.** La regla dice «al menos 5 días antes del vencimiento», pero el plan de ejecución inicial decía «menos de 5 días → prioritario», que es la lectura contraria. El plan interpretó mal la regla. Además, no estaba definido a quién se alerta. → *Decisión de Kelly:* la alerta va a los **administradores y a los donantes**.
  3. **«Vencimiento» y «plazo de aprovechamiento» no se distinguen** en el lenguaje ubicuo. → *Hipótesis de Kelly:* depende del tipo de producto y del destino. En alimentos para consumo humano el vencimiento es fijo; si el excedente sirve para compostaje o abono, el plazo es otro. Se pidió una consulta de 10 fuentes académicas con cita verificable → `docs/research/fechas-consumo.md`. Resultado: son datos distintos. Se modela una **fecha límite** con tipo `vencimiento` (inocuidad) o `consumoPreferente` (calidad), y aparte el **plazo de aprovechamiento** (ventana operativa, siempre ≤ fecha límite). El destino compostaje queda fuera del MVP (`Posterior`). Lo de publicar con consumo preferente vencido queda como **P-DON-02**.
  4. **La lista de categorías admitidas no estaba en las fuentes permitidas.** Solo aparece en `propuesta.md` §5, que el prompt excluía. → *Decisión de Kelly:* se agrega `propuesta.md` §5 a las fuentes. Ojo: §5 **no trae una lista**, solo dice «categorías previamente definidas» y excluye la cadena de frío. La lista concreta debe definirse en `domain.md` de DON.
- **Prompt refinado (segunda vuelta, mostrado a Kelly y ejecutado el 29-nov):**
  > Actúas como analista de reglas de negocio del contexto DON (Donaciones e inventario) de RescateAlimentos Colombia. Usa únicamente estas fuentes: `docs/research/normativa.md`, `docs/research/fechas-consumo.md`, `docs/plan/propuesta.md` §5 (alcance y categorías admitidas) y §7 (reglas de negocio). No uses otro conocimiento externo sobre normativa colombiana. Ten en cuenta estas decisiones ya tomadas y no las reabras: (a) la inconsistencia de RN-01 sobre quién publica la resuelve IAM (P-DON-01), así que no la uses para DON; (b) la alerta de RN-10 se dirige a administradores y donantes; (c) el lote tiene una fecha límite con tipo `vencimiento` o `consumoPreferente` y, aparte, un plazo de aprovechamiento menor o igual a esa fecha. Para cada regla que afecte la publicación, el vencimiento o las categorías admitidas de un lote: (1) cita la fuente exacta; (2) razona en un paso qué impone sobre DON; (3) si la regla ya existe, no la reformules, solo indica cómo aplica; (4) si no hay fuente, márcala `[POR VERIFICAR]`. Al final, propone una lista inicial de categorías admitidas para el piloto que respete la exclusión de cadena de frío de §5, y marca cada categoría como propuesta del equipo, no como norma.
- **Resultado válido y cómo se verificó:**
  - Primera vuelta: se comparó contra `normativa.md` §1–2 y `propuesta.md` §7. Las citas de ley coinciden con el texto de `normativa.md`.
  - Fuentes académicas: los metadatos de las 10 se verificaron en la API de Crossref, y el contenido se tomó del resumen o del texto (ver la columna «Verificado» de `fechas-consumo.md`).
  - Segunda vuelta: se verificó contra el texto oficial de la Res. 5109 de 2005 (ver la tercera iteración).
- **Respuesta obtenida (segunda vuelta, extracto):**
  - *Reglas confirmadas:* RN-03, RN-10, RN-04, RN-05, RN-12 y RN-09, con el mismo alcance que en la primera vuelta. Se agrega el invariante «plazo de aprovechamiento ≤ fecha límite» (decisión c).
  - *Candidatas:*
    - RN-13: el donante declara que el alimento es apto para consumo humano.
    - En el MVP el destino es solo el consumo humano (Ley 1990 art. 3).
    - Datos de rotulado: `[POR VERIFICAR]`.
    - Categorías aceptadas por cada receptora: `[POR VERIFICAR]`.
  - *Categorías propuestas:*
    - CAT-01 Panadería seca
    - CAT-02 Granos, cereales, harinas y pastas secas
    - CAT-03 Enlatados y conservas cerradas
    - CAT-04 Frutas y hortalizas frescas a temperatura ambiente
    - CAT-05 Snacks y confitería empacados
    - CAT-06 Bebidas y lácteos UHT cerrados
    - Excluidas: carnes, pescados, huevos, lácteos refrigerados, congelados, comidas preparadas y cualquier producto que exija refrigeración.
- **Qué falló o quedó ambiguo (segunda vuelta):**
  - **A. Las frutas y hortalizas frescas no tienen fecha rotulada**, así que no encajan en la decisión (c), que suponía una fecha límite en todo lote. → *Decisión de Kelly:* el donante declara una **fecha límite estimada**.
  - **B. RN-10 no decía cómo tratar la fecha de consumo preferente.** La ley habla solo de «fecha de vencimiento». → *Decisión de Kelly:* **el tipo de fecha sí importa**.
  - **C. Las categorías CAT-06 y los huevos dependen del rotulado colombiano**, que no estaba verificado. → *Decisión de Kelly:* seguir el rotulado de la ley colombiana y buscarlo en la web si no se conoce.
  - *Error del modelo:* en la primera versión de `fechas-consumo.md` escribió que RN-10 usaba el plazo de aprovechamiento. RN-10 se calcula sobre la fecha límite. Se corrigió en §4.2.
  - *Decisión de Kelly:* acepta la lista de categorías CAT-01 a CAT-06 y las exclusiones.
- **Tercera iteración (investigación, no es un prompt nuevo):** búsqueda web del rotulado oficial. Se encontró la **Res. 5109 de 2005** (MinProtección) en el normograma del INVIMA → `fechas-consumo.md` §3. Resultado:
  - Los nombres del lenguaje ubicuo se alinean con la norma: `consumoPreferente` pasa a llamarse **`duracionMinima`**. Se agrega el tipo **`estimada`** para los productos que el num. 5.6.3 g) exime de fecha (frutas y hortalizas sin pelar, panadería de 24 horas, panela, sal, azúcar, confitería de azúcares) y para los frescos a granel, que quedan fuera del art. 2.
  - RN-10 por tipo:
    - `vencimiento`: regla de 5 días, porque es el término de la ley.
    - `duracionMinima`: regla de 5 días por analogía.
    - `estimada`: no aplica.

    Las dos últimas fueron propuestas del modelo. *Kelly las confirmó el 29-nov.*
  - Esto confirma que CAT-01 (en parte), CAT-04 y CAT-05 (en parte) son de fecha `estimada`.
  - Verificación: la URL oficial se consultó el 2026-11-29. Los extractos se obtuvieron con una herramienta de lectura web y **deben cotejarse con el texto oficial antes del PR**.
- **Artefactos afectados:**
  - `docs/research/fechas-consumo.md` (nuevo; §3 rotulado, §4 conclusión).
  - Pendientes P-DON-01 (para IAM), P-DON-02 (equipo) y P-DON-03 (para CUM).
  - `domain.md`: invariantes, VO de fecha límite con tipo `vencimiento | duracionMinima | estimada`, plazo de aprovechamiento y categorías CAT-01 a CAT-06.
  - `requirements.md`: RF-DON-01 y RF-DON-04 (RN-10).
- **Estado:** cerrada el 29-nov. Quedan abiertos P-DON-01 a P-DON-03 y el cotejo de los extractos de la Res. 5109 con el texto oficial.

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
