# Bitácora de Prompt Engineering — consolidada

Consolida: David. Cada módulo mantiene su propia bitácora en `docs/specs/<contexto>/prompt-logbook.md`; aquí se reúnen las entradas más representativas y la configuración de las Skills/Tools.

## Configuración de Skills/Tools

| Skill | Responsable | Ubicación | Propósito | Estado |
|---|---|---|---|---|
| domain-modeler | Yeiner | `.opencode/skills/domain-modeler/` | Impacto de un cambio en el modelo DDD | pendiente |
| spec-writer | Kelly | `.opencode/skills/spec-writer/` | Actualiza RF/NFR y escenarios conservando IDs | pendiente |
| bdd-validator | Jose | `.opencode/skills/bdd-validator/` | Valida Gherkin y detecta regresiones | pendiente |
| rtm-auditor | David | `.opencode/skills/rtm-auditor/` | Audita y actualiza la RTM (script determinista + revisión semántica) | implementada; evidencia: `caso-1`, `caso-2`; falta el caso común |

## Plantilla de entrada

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

## Entradas

Entradas representativas (texto completo en la bitácora de cada contexto):

| ID | Contexto | Tema | Hallazgo |
|---|---|---|---|
| PL-CUM-01 | CUM | Verificación normativa | El resumen afirmaba que la Ley 2536/2025 permite donar alimentos vencidos; el texto oficial no lo dice. Se corrigió con verificación en fuente primaria |
| PL-CUM-02 | CUM | Originalidad | Se encontró EatCloud (comercial); la diferenciación se reformuló |
| PL-CUM-03 | CUM | Especificación de CUM | La auditoría con `rtm-auditor` detectó dos reglas declaradas sin escenario que las verificara; se corrigieron los escenarios |
| PL-CUM-04 | CUM | Few-Shot: datos inválidos en el soporte | Los ejemplos fijaron el estilo pero no el dominio: el modelo trató un evento como comando rechazable. Con invariantes y semántica explícitos salió bien, y se descubrió un invariante faltante (costo ≥ 0) y una excepción no prevista a RN-11 |
| PL-CUM-05 | CUM | Chain-of-Thought: concurrencia | Prompt directo: 1 escenario. Con razonamiento paso a paso: 9 secuencias y 5 escenarios, incluidos casos que la línea base omitió (caída antes de confirmar, consecutivo, anulación). Contradicción con PL-CUM-04 resuelta |
