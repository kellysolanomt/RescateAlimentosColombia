# Plan de trabajo — Primera entrega

RescateAlimentos Colombia · UNAL ISIA 2026-II

**Fecha oficial:** lunes 30 de noviembre de 2026, antes de las 23:59 COT. **Cierre interno propuesto:** 20:00 del mismo día.

**Grupo 2** → informe `grupo-2-e1.pdf`. Ajustado el 29-nov (ver `ajustes-2026-11-29.md`).

## Objetivo
Establecer la base analítica, conceptual y de especificación formal (módulos 1 y 2). No se requiere construir todavía el aplicativo completo; sí implementar y validar las Skills. Las specs serán el insumo de los agentes de codificación en E2: deben ser precisas y tener IDs estables.

## Tareas individuales
| ID | Responsable | Actividad |
|---|---|---|
| Y-01 | Yeiner | Investigar desperdicio alimentario en Colombia, criticidad y riesgo |
| Y-02 | Yeiner | Comparar soluciones existentes y justificar diferenciación (hay una base en `docs/research/originalidad.md`: revisar y ampliar) |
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
| J-02 | Jose | Modelar reservas, recogida directa y entregas (transportador fuera del MVP) |
| J-03 | Jose | Reglas de concurrencia, cancelación e idempotencia |
| J-04 | Jose | Requisitos y BDD del módulo |
| J-05 | Jose | Diagramas, RTM y bitácora |
| J-06 | Jose | Implementar y validar bdd-validator |
| D-01 | David | Investigar normativa y requisitos sanitarios (base en `docs/research/normativa.md`) |
| D-02 | David | Modelar validaciones, auditoría y soporte de certificado de donación |
| D-03 | David | Especificar la prevalidación de donaciones con IA (agente + RAG + MCP + *fallback*) |
| D-04 | David | Requisitos y BDD del módulo |
| D-05 | David | Diagramas, RTM y bitácora |
| D-06 | David | Implementar y validar rtm-auditor |

## Entregables por persona
Metas mínimas, ajustadas al tiempo que queda (los números son orientativos, no del enunciado):

- Un Bounded Context, lenguaje ubicuo, agregados, entidades y Value Objects.
- 4–5 RF y 2 NFR, cada uno con prioridad `MVP` o `Posterior` y criterios Gherkin verificables; 6–8 escenarios, incluidos negativos y de borde.
- Un diagrama de dominio y uno de proceso (fuentes Mermaid).
- RTM del contexto y bitácora con 2–3 iteraciones **reales** de prompts (técnica y motivo, prompt inicial, respuesta, defecto o ambigüedad, refinamiento y validación). Registrar mientras se trabaja, no después.
- Una Skill de la cadena de cambio (ver `.opencode/skills/README.md`) con su evidencia. El mínimo oficial es dos Skills por equipo y la meta es cuatro. Si falta tiempo, se priorizan `domain-modeler` y `rtm-auditor`.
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

## Cronograma (replanificado el 29-nov)
| Cuándo | Actividad |
|---|---|
| 29 nov., noche | DDD y requisitos de cada contexto, empezando por el MVP; bitácora mientras se trabaja |
| 30 nov., hasta 12:00 | Escenarios Gherkin, RTM del contexto y Skill con su caso de cambio |
| 30 nov., 12:00–17:00 | Revisión cruzada por PR y merge a `main`; consolidación de la RTM (Jose) y de la bitácora y Skills (David) |
| 30 nov., 17:00–20:00 | Informe `grupo-2-e1` y PDF (cierre interno a las 20:00) |
| 30 nov., antes de 23:59 | Tag `v0.1.0` y envío único en Classroom |

Revisiones: Yeiner → Kelly → Jose → David → Yeiner (cada autor entrega al siguiente revisor). En E1, ramas `feature/*` hacia `main` por PR.

## Checklist final
- [ ] Justificación contextual, criticidad y comparación de alternativas existentes.
- [ ] DDD completo, SDD, NFR cuantitativos y criterios Gherkin por requisito.
- [ ] RTM consolidada y fuentes de diagramas.
- [ ] Bitácora consolidada y Skills con evidencias.
- [ ] PDF único grupo-2-e1.pdf con las siete secciones oficiales en orden.
- [ ] Repositorio con /docs/specs y tag v0.1.0 verificable.
- [ ] Envío único en Classroom con URL del repositorio y tag.

## Pendientes y supuestos
Resueltos el 29-nov: IA en ejecución (sí, un módulo), stack (el de los talleres), número de grupo (2), y base de originalidad y normativa (`docs/research/`). Quedan pendientes los ítems `[POR VERIFICAR]` de `docs/research/`. Las cantidades individuales, asignaciones, cuatro Skills y cierre interno son propuestas del equipo, no exigencias oficiales. Si el tiempo es insuficiente, priorizar cobertura de requisitos oficiales y dos Skills bien validadas. Fuente: PDF oficial «Entregable 1 - Fundamentos de Ingeniería de Software asistida por IA», 2026-II.
