# Bitácora de Prompt Engineering — consolidada

Consolida: David. Cada módulo mantiene su propia bitácora en `docs/specs/<contexto>/prompt-logbook.md`; aquí se reúnen las entradas más representativas y la configuración de las Skills/Tools.

## Configuración de Skills/Tools

| Skill | Responsable | Ubicación | Propósito | Estado |
|---|---|---|---|---|
| domain-modeler | Yeiner | `.opencode/skills/domain-modeler/` | Impacto de un cambio en el modelo DDD | pendiente |
| spec-writer | Kelly | `.opencode/skills/spec-writer/` | Actualiza RF/NFR y escenarios conservando IDs | pendiente |
| bdd-validator | Jose | `.opencode/skills/bdd-validator/` | Valida Gherkin y detecta regresiones | pendiente |
| rtm-auditor | David | `.opencode/skills/rtm-auditor/` | Audita y actualiza la RTM | pendiente |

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
