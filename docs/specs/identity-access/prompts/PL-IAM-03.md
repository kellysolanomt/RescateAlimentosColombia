# PL-IAM-03 — Diagramas y Skill incremental

Fecha: 2026-11-30 · Responsable: Yeiner · Herramienta: Codex · Modelo informado: GPT-6, variante no expuesta.

## Procedencia

Solicitud literal: «Listo, sigamos», acompañada de referencia a .opencode/skills/README.md. El siguiente texto es una reformulación preparada y aplicada por el asistente.

## Prompt aplicado

Actúa como modelador DDD del contexto IAM de Yeiner. Lee la cadena de Skills del equipo y el modelo, requisitos y BDD existentes. Produce fuentes Mermaid de dominio y proceso que respeten estados, membresías y verificación por perfil. Distingue propuestas pendientes en los contratos; no cierres la carrera entre autorización y suspensión. Define domain-modeler como Skill de análisis incremental, no como generador de un proyecto desde cero. Pruébala con el cambio común de receptoras ESAL con logística certificada y con una entrada ambigua, conservando las salidas reales. Si el cambio ya está incorporado, informa ese hecho y evita duplicar requisitos. No modifiques contextos ajenos ni simules haber ejecutado las otras Skills.

## Salidas

Fuentes [domain.mmd](../domain.mmd) y [process.mmd](../process.mmd); [Skill](../../../../.opencode/skills/domain-modeler/SKILL.md). Resultados de aplicación y límites en la evidencia de la Skill y en la bitácora IAM.
