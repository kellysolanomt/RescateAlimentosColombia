# Plan de trabajo — Primera entrega

RescateAlimentos Colombia · UNAL ISIA 2026-II

**Fecha oficial:** lunes 30 de noviembre de 2026, antes de las 23:59 COT. **Cierre interno propuesto:** 20:00 del mismo día.

## Objetivo
Establecer la base analítica, conceptual y de especificación formal (módulos 1 y 2). No se requiere construir todavía el aplicativo completo; sí implementar y validar las Skills.

## Tareas individuales
| ID | Responsable | Actividad |
|---|---|---|
| Y-01 | Yeiner | Investigar desperdicio alimentario en Colombia, criticidad y riesgo |
| Y-02 | Yeiner | Comparar soluciones existentes y justificar diferenciación |
| Y-03 | Yeiner | Modelar usuarios, organizaciones y seguridad |
| Y-04 | Yeiner | Requisitos y BDD del módulo |
| Y-05 | Yeiner | Diagramas, RTM y bitácora |
| Y-06 | Yeiner | Implementar y validar domain-modeler |
| K-01 | Kelly | Identificar reglas de donaciones |
| K-02 | Kelly | Modelar alimentos, lotes e inventarios |
| K-03 | Kelly | Definir estados y transiciones |
| K-04 | Kelly | Requisitos y BDD del módulo |
| K-05 | Kelly | Diagramas, RTM y bitácora |
| K-06 | Kelly | Implementar y validar spec-writer |
| J-01 | Jose | Crear repositorio y convenciones |
| J-02 | Jose | Modelar reservas, transporte y entregas |
| J-03 | Jose | Reglas de concurrencia, cancelación e idempotencia |
| J-04 | Jose | Requisitos y BDD del módulo |
| J-05 | Jose | Diagramas, RTM y bitácora |
| J-06 | Jose | Implementar y validar bdd-validator |
| D-01 | David | Investigar normativa y requisitos sanitarios |
| D-02 | David | Modelar validaciones y auditoría |
| D-03 | David | Diseñar alcance complementario de IA |
| D-04 | David | Requisitos y BDD del módulo |
| D-05 | David | Diagramas, RTM y bitácora |
| D-06 | David | Implementar y validar rtm-auditor |

## Entregables por persona
- Un Bounded Context, lenguaje ubicuo, agregados, entidades y Value Objects.
- 5–6 RF y 2–3 NFR como metas internas. Cada requisito con criterios Gherkin verificables; 8–10 escenarios orientativos, ampliables.
- Un diagrama de dominio y uno de proceso (fuentes Mermaid/BPMN).
- RTM individual, bitácora con 3–4 iteraciones de prompts (técnica y motivo, prompt inicial, respuesta, defecto o ambigüedad, refinamiento y validación).
- Una Skill con definición, prueba de cambio incremental, resultado esperado/observado y corrección de alucinaciones o regresiones. El mínimo oficial es dos Skills por equipo; cuatro es una meta propuesta.
- Hallazgos y lecciones aprendidas.

NFR consolidados: P95/P99 en ms, RPS, disponibilidad (%) y tolerancia a fallos; acordar carga, entorno, medición y umbrales. No presentar objetivos como resultados medidos.

## Consolidación del informe (estructura oficial)
| Sección | Responsable de consolidar |
|---|---|
| Equipo: identificador, nombres completos y correos institucionales | Jose |
| Sistema de software/problema, arquitectura y URL del tag | Jose |
| Delimitación del problema y DDD | Yeiner (contexto), Kelly (DDD) |
| Especificación formal SDD y BDD | Kelly (con aportes de todos) |
| Prompt Engineering y modelos de razonamiento | David |
| Configuración de Skills/Tools | David |
| Hallazgos y lecciones aprendidas | Yeiner (con aportes de todos) |

Jose consolida RTM y tag; David consolida prompt-logbook. Todos revisan el PDF. Un integrante acordado realiza el envío único.

## Repositorio
```text
rescate-alimentos/
├── docs/specs/
│   ├── identity-access/          # Yeiner
│   ├── donations-inventory/     # Kelly
│   ├── reservations-logistics/   # Jose
│   ├── compliance-traceability/ # David
│   ├── rtm.csv
│   └── prompt-logbook.md
├── docs/architecture/
├── docs/research/
├── .opencode/skills/
└── README.md
```
Cada carpeta de módulo incluye domain.md, requirements.md, scenarios.feature, diagramas .mmd, traceability.csv y prompt-logbook.md. Las Skills tendrán SKILL.md y evidencias de validación.

## Cronograma
| Fecha | Actividad |
|---|---|
| 27 nov. | Aprobar idea, alcance, contratos y repositorio |
| 28 nov. | Investigación, DDD y especificaciones individuales |
| 29 nov. | BDD, Skills, RTM, bitácoras y revisión cruzada |
| 30 nov. | Consolidación, validación, tag y envío |

Revisiones: Yeiner → Kelly → Jose → David → Yeiner (cada autor entrega al siguiente revisor). Ramas feature por módulo hacia develop y main.

## Checklist final
- [ ] Justificación contextual, criticidad y comparación de alternativas existentes.
- [ ] DDD completo, SDD, NFR cuantitativos y criterios Gherkin por requisito.
- [ ] RTM consolidada y fuentes de diagramas.
- [ ] Bitácora consolidada y Skills con evidencias.
- [ ] PDF único grupo-X-e1.pdf con las siete secciones oficiales en orden.
- [ ] Repositorio con /docs/specs y tag v0.1.0 verificable.
- [ ] Envío único en Classroom con URL del repositorio y tag.

## Pendientes y supuestos
Validar originalidad, normativa y alcance obligatorio de IA en ejecución. Las cantidades individuales, asignaciones, arquitectura, cuatro Skills y cierre interno son propuestas del equipo, no exigencias oficiales. Si el tiempo es insuficiente, priorizar cobertura de requisitos oficiales y dos Skills bien validadas. Fuente: PDF oficial «Entregable 1 - Fundamentos de Ingeniería de Software asistida por IA», 2026-II.
