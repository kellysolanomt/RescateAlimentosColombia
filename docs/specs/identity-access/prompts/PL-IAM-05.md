# PL-IAM-05 — Cierre, validaciones y revisión cruzada

Fecha: 2026-11-30 · Autor: Yeiner · Herramienta: Codex · Modelo informado: GPT-6, variante no expuesta.

Solicitud literal: «listo, está bien», con referencia a AGENTS.md; acepta sincronizar, validar y preparar la revisión/PR.

## Prompt refinado aplicado

Actúa como responsable IAM de Yeiner. Relee AGENTS.md, consulta origin y el estado real de los PR. Integra únicamente cambios aprobados disponibles en main; examina ramas abiertas en una copia temporal para no confundir pruebas de integración documental con merges. Busca un intérprete permitido para ejecutar el auditor RTM y valida sintaxis Gherkin, estructura de domain-modeler y renderizado Mermaid. Registra fallos y correcciones reales. Revisa CUM contra DON/RES/IAM y documenta hallazgos con ejemplos reproducibles y referencias, sin editar carpetas ajenas ni publicar comentarios de revisión. Prepara un PR borrador de IAM con resultados y pendientes explícitos; no apruebes ni fusiones PRs.

## Salidas

[Validación](../validacion-e1.md) y [revisión de integración](https://github.com/kellysolanomt/RescateAlimentosColombia/pull/1#pullrequestreview-6122187731). El cierre corrige el estado histórico de los bloqueos sin borrar entradas anteriores.
