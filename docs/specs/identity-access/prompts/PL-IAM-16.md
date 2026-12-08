# PL-IAM-16 — Skill spec-to-tests y cinco escenarios ejecutables

2026-12-07 · Yeiner · Codex · GPT-6 (variante no expuesta).

Solicitud literal: «sigue, sin pedirme permisos con la skill».

Reformulación del asistente: crear Skill en skills/ conforme al plan E2; añadir pytest-bdd explícitamente, enlazar cinco escenarios originales (uno por RF MVP) y ejecutar evidencia de sensibilidad y regresión sin afirmar cobertura completa ni revisión humana independiente.

Fuentes leídas: skill-creator, AGENTS/constitución vigentes, requirements/scenarios/RTM IAM y casos de uso/repositorios actuales. Consulta técnica: documentación oficial pytest-bdd y repositorio pytest-dev/pytest-bdd; enlaces y fecha en la evidencia. La autorización del usuario cubrió la Skill; las ventanas de aprobación de red/Docker son controles del entorno, no un requisito de la Skill.

Iteración real: bindings sin pasos → cinco StepDefinitionNotFoundError; pasos sobre servicios reales y TestClient → cinco pasan. Ajuste de comprobaciones: inventario comparado con snapshot sintético y outbox explícito, para evitar confundir ausencia de decisión con ausencia de evento. Copia temporal cambia expiración esperada en un segundo → AssertionError detectado. No se presenta ese defecto sembrado como error espontáneo de IA ni revisión humana.

Regresión final con PostgreSQL: 156 pruebas pasan (151 previas + 5 BDD), un aviso previo TestClient/httpx; Ruff/formato correctos, guard 0 violaciones/2 avisos; quick_validate valida estructura. La [evidencia completa](../../../../skills/spec-to-tests/evidence/iam.md) registra alcance y límites.

Pendientes: 36 escenarios no enlazados a BDD, NFR sin medición, Actor/integración intercontextos, política de suspensión con RES y revisión Kelly. No modificar consolidada ni constitución compartida para eliminar sus avisos/TODO sin coordinación.
