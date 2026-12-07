# PL-IAM-08 — Diseño previo al código E2

Fecha: 2026-12-06. Herramienta: Codex. Modelo: GPT-6 (variante no expuesta en el registro).

Solicitud literal: «Listo, sigamos», tras acordar avanzar mediante commits por resultado.

Reformulación del asistente: preparar plan y diseño de IAM a partir del contrato real y E1, conservando IDs y pendientes; proponer ADR-006 y separar hipótesis de comportamiento implementado. Esta reformulación no es un mensaje adicional del usuario ni una exportación de OpenCode.

Hallazgo: JWT sin estado contradice la revocación inmediata. Se propone sesión persistida, sin presentar una biblioteca o configuración criptográfica no verificadas como decisión final. La consulta de organización no reemplaza el acuerdo pendiente sobre suspensión concurrente.

Resultado: plan preliminar, investigación local parcial, datos, tabla HTTP inicial, secuencia Mermaid y guía futura de validación. Sin código ni pruebas de producto. El OpenAPI completo y el cierre de clarify/research siguen pendientes; no se afirma haber terminado todo el flujo Spec Kit.
