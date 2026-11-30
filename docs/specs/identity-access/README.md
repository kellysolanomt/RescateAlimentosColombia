# Identidad y acceso — código `IAM`

Responsable: **Yeiner** · Revisor: **Kelly**

Alcance: registro y autenticación, usuarios, organizaciones y perfiles, roles y permisos, verificación de organizaciones.

Estado: modelo, 6 RF (5 MVP y 1 Posterior), 2 NFR, 37 escenarios y RTM redactados para revisión. Fuentes Mermaid de [dominio](./domain.mmd) y [proceso](./process.mmd) renderizadas en Mermaid Live. La [Skill domain-modeler](../../../.opencode/skills/domain-modeler/SKILL.md) tiene evidencia de aplicación al cambio común y a una entrada ambigua. Auditor RTM: 0 errores; parser Gherkin y validador de Skill correctos. Véanse [validación y avisos](./validacion-e1.md) y [revisión publicada de CUM](https://github.com/kellysolanomt/RescateAlimentosColombia/pull/1#pullrequestreview-6122187731) y [bitácora](./prompt-logbook.md). No hay aplicación implementada ni métricas de ejecución medidas.

## Archivos esperados

| Archivo | Contenido |
|---|---|
| `domain.md` | Bounded Context, lenguaje ubicuo, agregados, entidades, value objects, invariantes y eventos de dominio. |
| `requirements.md` | RF-IAM-NN y NFR-IAM-NN (SDD); cada uno enlaza sus escenarios. |
| `scenarios.feature` | Escenarios Gherkin etiquetados con el ID del requisito (`@RF-IAM-01`). |
| `*.mmd` | Diagrama de dominio y diagrama de proceso (Mermaid). |
| `traceability.csv` | RTM del módulo, mismas columnas que `../rtm.csv`. |
| `prompt-logbook.md` | Bitácora del módulo (plantilla en `../prompt-logbook.md`). |

En la RTM local, Especificado indica requisito redactado, no aprobación ni implementación. Jose unifica el vocabulario de estados al consolidar.
