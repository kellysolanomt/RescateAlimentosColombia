# Bitácora de Prompt Engineering — consolidada

Consolida: David. Cada contexto mantiene su bitácora completa en `docs/specs/<contexto>/prompt-logbook.md`, con los prompts literales en su carpeta `prompts/` cuando son extensos. Aquí se reúnen la configuración de las Skills/Tools, las técnicas aplicadas y las iteraciones más representativas. Corte: 30-nov-2026, con 24 entradas en total (IAM 6, DON 8, RES 4, CUM 6).

## 1. Herramientas y modelos

| Integrante | Contexto | Herramienta | Modelo |
|---|---|---|---|
| Yeiner | IAM | Codex | GPT-6 |
| Kelly | DON | Claude Code | Claude Opus 5.5 |
| Jose | RES | Codex | GPT-6 |
| David | CUM | Claude Code | Claude Opus 5.5 (subagentes sin contexto previo en PL-CUM-04 y PL-CUM-05) |

## 2. Configuración de Skills/Tools

Las cuatro Skills forman una cadena de cambio (`.opencode/skills/README.md`): reciben un **cambio**, no generan desde cero, y conservan los IDs existentes. Cada una tiene `SKILL.md` (frontmatter `name` y `description` más instrucciones) y una carpeta `evidence/` con los casos aplicados y las correcciones.

```text
cambio ──► domain-modeler ──► spec-writer ──► bdd-validator ──► rtm-auditor
           (impacto DDD)      (RF/NFR y       (regresiones      (consistencia
                               escenarios)     en Gherkin)       de la RTM)
```

| Skill | Responsable | Entrada | Salida | Evidencia | Estado |
|---|---|---|---|---|---|
| `domain-modeler` | Yeiner | Cambio + `domain.md` de los contextos | Delta del modelo y tabla de impacto (RF, ESC, fila RTM) para spec-writer | `evidence/caso-1.md` (RN-01, ESAL), `caso-2.md`, `correcciones.md` y `cadena-rn01.md` (caso común por las cuatro Skills) | Validada |
| `spec-writer` | Kelly | Informe de impacto + `requirements.md` y `.feature` | RF/NFR y escenarios actualizados con IDs conservados | `evidence/caso-1.md` (con copia candidata), `caso-2.md`, `correcciones.md` (C-1 a C-6) | Validada, v2 |
| `bdd-validator` | Jose | `.feature` y requisitos antes y después | Hallazgos por severidad: etiquetas huérfanas, requisitos sin escenario, cobertura perdida | `evidence/caso-rn-01.md`, `correcciones.md` | Validada |
| `rtm-auditor` | David | `traceability.csv`, `rtm.csv`, requisitos y `.feature` | Reporte de errores y avisos; RTM actualizada | `scripts/audit_rtm.py` (determinista, solo biblioteca estándar), `evidence/caso-1.md`, `caso-2.md` (5 defectos sembrados), `correcciones.md` | Validada |

Verificación del repositorio integrado (los cuatro contextos, 30-nov): `audit_rtm.py` da **0 errores y 36 avisos** sobre 36 requisitos y 129 escenarios. Los 36 avisos son `CONSOLIDADA_DESACTUALIZADA`: la RTM global `docs/specs/rtm.csv` aún no refleja los requisitos de los contextos. Cero errores no significa consolidación terminada. El parser `gherkin-official` acepta los cuatro `.feature`.

**Caso común de la cadena.** La precisión de RN-01 (receptoras ESAL con objeto social y logística certificada) se recorrió por las cuatro Skills en `.opencode/skills/domain-modeler/evidence/cadena-rn01.md`, con la entrada, lo esperado y lo observado en cada una. Límite: es una revalidación documental de un cambio ya realizado, hecha por el mismo asistente, no una nueva generación ni una revisión independiente. Queda para la E2 una ejecución prospectiva e independiente de la cadena con un cambio nuevo.

## 3. Técnicas aplicadas

| Técnica | Dónde | Por qué se eligió | Qué aportó |
|---|---|---|---|
| Rol con restricciones | Todas las entradas | Fijar convenciones (`AGENTS.md`), separar decisiones cerradas de pendientes y evitar que el modelo invente reglas | Base común; `[PENDIENTE]` en lugar de supuestos |
| Fuentes cerradas / verificación en fuente primaria | PL-CUM-01, PL-DON-01, PL-IAM-04, PL-CUM-06 | La normativa y los competidores no admiten resúmenes sin cita | Corrigió dos afirmaciones falsas: alimentos vencidos (Ley 2536) y EatCloud «solo comercial» |
| Few-Shot | PL-CUM-04, PL-DON-02, PL-DON-04 | Copiar el formato y las etiquetas de especificaciones reales del equipo | Transmitió el estilo, pero no el dominio (PL-CUM-04) |
| Chain-of-Thought | PL-CUM-05 (contra un prompt directo como línea base), PL-DON-01, PL-DON-06 | En concurrencia los defectos están en las secuencias que nadie enumera | 9 secuencias y 5 escenarios, contra 1 escenario del prompt directo |
| Extended Thinking | PL-DON-03 | El enunciado lo sugiere para casos borde complejos: carreras con RES y faltantes | Detectó I-LOT-5 incompleto y el estado `Cerrado` |
| Caso de regresión controlado | PL-RES-02, `rtm-auditor` caso 2 | Probar la Skill con defectos conocidos y no solo con la especificación real | Una etiqueta de regla sin aserción no acredita cobertura |
| Ejemplo concreto del integrante | PL-RES-03, PL-DON-03 | Resolver una ambigüedad con un caso real: 30 panes reservados, 10 entregados | Recogida parcial declarada por el donante y faltante fuera del catálogo |

## 4. Iteraciones representativas

| ID | Contexto | Técnica | Qué falló o quedó ambiguo | Cómo se refinó y verificó |
|---|---|---|---|---|
| PL-CUM-01 | CUM | Fuente primaria | El resumen afirmaba que la Ley 2536/2025 permite donar alimentos vencidos | Citas textuales de los normogramas oficiales: ninguna de las tres leyes lo regula. RN-03 se reclasificó como decisión de producto |
| PL-CUM-02 | CUM | Búsqueda dirigida | Concluyó que EatCloud era solo comercial, con base en prensa | Corregido el 30-nov con la página oficial (PL-IAM-04): tiene un plan gratuito de 3 donaciones al mes. La originalidad se replanteó como combinación del flujo |
| PL-CUM-04 | CUM | Few-Shot + rol | Trató un evento de dominio como un comando rechazable; IDs en colisión; sin etiquetas RN | Semántica de evento, invariantes y supuestos explícitos en el prompt: 6 escenarios válidos e I-SOP-6 nuevo |
| PL-CUM-05 | CUM | Chain-of-Thought vs. directo | El prompt directo dio 1 escenario e inventó el evento «SoporteEmitido» | CoT en 3 pasos: 5 escenarios de concurrencia y la idempotencia en dos niveles |
| PL-CUM-06 | CUM | Verificación contra otros contextos | 3 defectos de significado que `rtm-auditor` no veía: fechas, lotes contados como soportes y «exactamente una publicación» | Contraste con DON e IAM: ESC-CUM-30 y 31 nuevos y 7 escenarios ajustados con sus IDs |
| PL-DON-03 | DON | Extended Thinking | I-LOT-5 no cuadraba; «Vencido» era ambiguo; el modelo citó una fuente no autorizada | Campo `cantidadNoAprovechada`, estado `Cerrado` y la cita reemplazada por RF-RES-04 |
| PL-DON-04 | DON | Few-Shot + rol | El modelo propuso 50 RPS en el catálogo, cuatro veces la carga estimada del piloto | Kelly preguntó cómo se validaría; se recalculó con 60 receptoras (≈12 RPS) y se fijaron 15 RPS |
| PL-DON-06 | DON | Rol + CoT (Skill) | La Skill escribió escenarios imposibles (ESC-DON-42/43) y el auditor dio 0 errores | Nuevo paso en `spec-writer`: comprobar la alcanzabilidad contra la máquina de estados |
| PL-RES-02 | RES | Regresión controlada | Una variante sin el caso negativo de RN-01 conservaba la etiqueta en el positivo | `bdd-validator` exige rechazo con inventario intacto, no solo la etiqueta |
| PL-RES-03 | RES | Ejemplo del integrante | El borrador suponía que se recogía siempre lo reservado | ESC-RES-10: el donante declara lo entregado; el faltante se acordó con DON (opción B) |
| PL-IAM-02 | IAM | Rol + ejemplo de etiquetas | Rechazo y reenvío sin escenarios; «respuesta tardía» sin plazo | ESC-IAM-27 a 30 y un plazo de 2 s, conservando los 26 IDs previos |
| PL-IAM-04 | IAM | Fuentes primarias | La base heredada decía que EatCloud era solo de pago y que no había datos oficiales posteriores a 2016 | Páginas oficiales de EatCloud y ABACO y datos del DANE (ENA 2023) |

## 5. Hallazgos transversales

1. **La auditoría estructural es necesaria pero no suficiente.** En DON (C-1), RES (PL-RES-02) y CUM (PL-CUM-06), `audit_rtm.py` dio 0 errores mientras había defectos de significado. En IAM, `domain-modeler` encontró que RN-01 no tenía un caso negativo por cada criterio (ESC-IAM-31 y 32). Los encontraron la relectura contra el dominio, las Skills semánticas y la revisión cruzada entre integrantes.
2. **Few-Shot transmite forma, no dominio.** Los ejemplos fijan el estilo y las etiquetas, pero las reglas del negocio deben ir explícitas en el prompt.
3. **Las afirmaciones externas exigen fuente primaria siempre.** Se aplicó a la normativa desde el inicio (PL-CUM-01), pero no al competidor (PL-CUM-02); el error se repitió hasta que otro integrante verificó.
4. **El modelo propone cifras sin base.** Las cargas de los NFR se recalcularon desde el tamaño del piloto (PL-DON-04). En E1 son objetivos, no mediciones.

## 6. Plantilla de entrada

Copiar este bloque por cada iteración registrada.

```markdown
### PL-<CTX>-NN — <título corto>

- **Fecha / autor / herramienta y modelo:**
- **Objetivo:** qué se quería obtener (regla de negocio, modelo DDD, RF/NFR, escenarios Gherkin…).
- **Técnica aplicada y por qué:** rol con restricciones / Few-Shot / Chain-of-Thought / Extended Thinking / …
- **Prompt inicial:** (literal)
- **Respuesta obtenida:** (extracto relevante)
- **Qué falló o quedó ambiguo:** alucinación, supuesto no pedido, regla contradictoria, métrica no cuantitativa…
- **Prompt refinado:** (literal; repetir respuesta/defecto si hubo más de una vuelta)
- **Resultado válido y cómo se verificó:** contra qué se comparó (enunciado, fuente, otra spec, revisión cruzada).
- **Artefactos afectados:** rutas de archivos e IDs (RF-…, RN-…, escenarios).
```
