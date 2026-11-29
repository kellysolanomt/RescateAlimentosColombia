# Plan general — RescateAlimentos Colombia

UNAL · ISIA 2026-II · **Grupo 2**: Yeiner, Kelly, Jose y David

> Ajustado el 29-nov-2026. Razones y fuentes: `ajustes-2026-11-29.md`.

## Objetivo
Construir una plataforma de libre acceso para redistribuir excedentes alimentarios entre donantes y organizaciones receptoras verificadas. El núcleo es software tradicional, con cumplimiento normativo colombiano incorporado al flujo. La IA está presente en todo el ciclo de vida: especificación, pipelines y codificación con agentes, y en operación un único módulo de prevalidación de donaciones.

## Responsabilidades permanentes
| Responsable | Bounded Context | Funcionalidades (MVP) | Responsabilidad transversal |
|---|---|---|---|
| Yeiner | Identidad y acceso (IAM) | Registro, autenticación, roles, verificación de organizaciones receptoras (Ley 1990 art. 8) | Seguridad, contexto del problema y originalidad |
| Kelly | Donaciones e inventario (DON) | Publicación, categorías, lotes, cantidades, vencimientos, catálogo y movimientos | Arquitectura de datos y modelo de dominio |
| Jose | Reservas y recogida (RES) | Reservas parciales, concurrencia, idempotencia, recogida directa con código, cancelaciones | Contratos, Git y CI/CD |
| David | Cumplimiento y trazabilidad (CUM) | Auditoría, soporte para certificado de donación, indicadores simples, prevalidación con IA (agente + RAG + MCP) | Evaluación de IA, normativa y calidad de especificaciones |

Cada propietario especifica, implementa (con agentes de codificación, a partir de sus specs), prueba y documenta su contexto.

## Stack (mismo de los talleres)
Python 3.12 + FastAPI con `uv`; arquitectura hexagonal (un paquete por contexto); PostgreSQL + pgvector; Docker Compose; pytest + BDD; Ruff; LangGraph + Gemini; MCP; GitHub Spec Kit + OpenCode; ADRs y `AGENTS.md`. Frontend web mínimo al final.

## Fases y relación con los talleres
| Fase | Contenido | Taller del curso que se reutiliza |
|---|---|---|
| E1 (30-nov) | Análisis y especificación: DDD, SDD, BDD, RTM, bitácora, Skills | Semanas 1–2: contexto, prompts, Spec Kit, Skills, ADRs |
| E2 | Arquitectura, contratos y primera implementación por contexto con Spec Kit | Semana 2: hexagonal + Spec Kit + PostgreSQL en contenedores |
| E3 | Módulo de IA (CUM), integración y pruebas end-to-end | Semana 3: agente LangGraph + pgvector + MCP + *fallback* |
| Final | CI/CD, despliegue, operación y sustentación (último sábado del módulo, antes del 19-dic) | Semanas siguientes |

Las fases posteriores se ajustarán a sus enunciados oficiales.

## Trabajo paralelo
Antes de implementar, acordar contratos, identificadores, estados, errores y convenciones. Monolito modular con adaptadores y mocks; ningún módulo accede directamente a las tablas de otro. Cada propietario simula lo que necesita de los demás: Yeiner simula operaciones; Kelly, identidad; Jose, inventario y organizaciones; David, donaciones y eventos. El contrato de reserva de inventario debe ser atómico, no una simple consulta de disponibilidad. Integración mediante PR pequeños y pruebas de contrato.

## Git y revisiones
| Autor | Rama | Revisor |
|---|---|---|
| Yeiner | feature/identity-access | Kelly |
| Kelly | feature/donations-inventory | Jose |
| Jose | feature/reservations-logistics | David |
| David | feature/compliance-traceability | Yeiner |

E1: `feature/*` → `main` por PR con revisión cruzada. Desde E2: `feature/*` → `develop` → `main` (decide Jose).

## Equilibrio
Meta orientativa: 25 % del esfuerzo por integrante, no una medición. Revisar la carga cada semana y, si un contexto excede el alcance, simplificarlo o redistribuirlo.
