# Skills del proyecto

Skills reutilizables para que la especificación evolucione de forma incremental (enunciado §2.d). El mínimo oficial son **dos**; la meta del equipo son cuatro.

| Skill | Responsable | Qué hace |
|---|---|---|
| `domain-modeler/` | Yeiner | Analiza un cambio en el modelo DDD y propone el impacto en agregados, lenguaje ubicuo y contextos. |
| `spec-writer/` | Kelly | Redacta o actualiza RF/NFR en formato SDD a partir de reglas de negocio. |
| `bdd-validator/` | Jose | Valida que cada requisito tenga escenarios Gherkin verificables y propaga cambios del dominio a los `.feature`. |
| `rtm-auditor/` | David | Audita la consistencia requisito ↔ regla ↔ escenario y actualiza la RTM. |

## Estructura de cada Skill

```text
<skill>/
├── SKILL.md            # frontmatter (name, description) + instrucciones
└── evidence/
    ├── caso-<n>.md     # cambio de entrada, salida esperada vs. observada
    └── correcciones.md # alucinaciones/regresiones detectadas y cómo se corrigió la Skill
```

La evidencia es obligatoria: el enunciado pide mostrar cómo se validaron las salidas y se corrigieron alucinaciones, ambigüedades o regresiones.
