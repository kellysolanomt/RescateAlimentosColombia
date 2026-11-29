# Skills del proyecto

Skills reutilizables para que la especificación **evolucione de forma incremental ante cambios**, sin reescribirla (enunciado §2.d). El mínimo oficial son **dos**; la meta del equipo son cuatro. Si falta tiempo, se priorizan `domain-modeler` y `rtm-auditor`, que corresponden a los dos ejemplos del enunciado.

## Cadena de cambio

Las cuatro Skills reciben un **cambio** (una regla nueva, un ajuste de alcance o un cambio en un agregado), no generan desde cero. Juntas forman una cadena:

```text
cambio ──► domain-modeler ──► spec-writer ──► bdd-validator ──► rtm-auditor
           (impacto DDD)      (actualiza      (valida Gherkin   (consistencia
                               RF/NFR y        y detecta         y actualización
                               escenarios)     regresiones)      de la RTM)
```

| Skill | Responsable | Entrada | Salida |
|---|---|---|---|
| `domain-modeler/` | Yeiner | Descripción del cambio + `domain.md` de los contextos | Lista de agregados, entidades, términos del lenguaje ubicuo, requisitos (IDs) y escenarios afectados, con el cambio propuesto en el modelo |
| `spec-writer/` | Kelly | Informe de impacto + `requirements.md` y `.feature` afectados | RF/NFR y escenarios actualizados **conservando los IDs existentes**, sin tocar lo que no cambió; los nuevos llevan ID siguiente y prioridad |
| `bdd-validator/` | Jose | `.feature` y `requirements.md` antes y después | Reporte: requisitos sin escenarios, Gherkin inválido, etiquetas huérfanas, escenarios que dejaron de cubrir una regla (regresiones) |
| `rtm-auditor/` | David | `rtm.csv`, `traceability.csv` de cada contexto, requisitos y `.feature` | Inconsistencias (IDs huérfanos, requisitos sin escenario, reglas sin requisito) y RTM actualizada |

## Evidencia común

Un mismo **cambio real** pasa por la cadena completa y deja evidencia en cada Skill. Cambio propuesto: *"Las organizaciones receptoras deben ser ESAL con logística certificada (Ley 1990 art. 8 num. 2)"*, que precisa RN-01 y afecta a IAM, RES y CUM. Cada Skill registra en su `evidence/` la entrada, la salida esperada frente a la observada, y las alucinaciones o regresiones detectadas con su corrección.

## Estructura de cada Skill

```text
<skill>/
├── SKILL.md            # frontmatter (name, description) + instrucciones
└── evidence/
    ├── caso-<n>.md     # cambio de entrada, salida esperada vs. observada
    └── correcciones.md # alucinaciones/regresiones detectadas y cómo se corrigió la Skill
```

La evidencia es obligatoria: el enunciado pide mostrar cómo se validaron las salidas y cómo se corrigieron alucinaciones, ambigüedades o regresiones. Referencia: la guía de construcción de Skills del material de la unidad 2 del curso.
