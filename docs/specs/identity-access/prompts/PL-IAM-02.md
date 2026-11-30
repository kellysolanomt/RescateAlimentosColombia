# PL-IAM-02 — Prompt refinado aplicado

Fecha: 2026-11-30 · Responsable: Yeiner · Herramienta: Codex · Modelo informado: GPT-6 (variante no expuesta).

## Procedencia

Solicitud original literal: «Si, se validó como desde mi cuenta, entonces vamos bien. Sigamos con lo que sigue».
El siguiente prompt es una reformulación aplicada por el asistente para ejecutar requisitos, BDD y RTM; no se atribuye literalmente al usuario.

## Prompt aplicado

Actúa como analista de requisitos del contexto IAM de RescateAlimentos Colombia, responsabilidad de Yeiner. Usa el dominio versionado, RN-01/RN-08 y los contratos propuestos en DON/RES/CUM. Redacta cinco RF y dos NFR, escenarios Gherkin en español y la RTM con las columnas consolidadas, en un mismo cambio coherente. Cada criterio debe apuntar a un ESC-IAM-NN estable y cada escenario a un requisito existente; usa etiquetas RN solo cuando apliquen. Ejemplo de correspondencia: una prohibición de publicar sin verificación corresponde a RN-01; una expiración de sesión es una política técnica y no requiere inventar una regla RN. Define datos, límites y resultados observables. Distingue metas de rendimiento de mediciones; propone entorno, carga, P95/P99, disponibilidad y recuperación comparables con DON/RES. No cierres documentos admitidos, verificación de donantes, suspensión de operaciones en curso ni carreras de integración sin acuerdo. Usa expedientes sintéticos para probar criterios documentales. Conserva pendientes, registra el resultado real y revisa consistencia antes de hacer commit.

## Técnica aplicada

Rol con restricciones, contexto del repositorio y ejemplo contrastado de etiquetado para evitar inventar reglas. No se solicitó ni registró razonamiento interno privado.

## Resultado

Salida completa: [requirements.md](../requirements.md), [scenarios.feature](../scenarios.feature) y [traceability.csv](../traceability.csv). Validaciones y límites en [la bitácora](../prompt-logbook.md).
