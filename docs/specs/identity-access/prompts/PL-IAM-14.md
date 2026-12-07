# PL-IAM-14 — Inicialización administrativa local

2026-12-07 · Yeiner · Codex · GPT-6 (variante no expuesta).

Solicitud literal: «si, entonces en lo que corresponde a mí sigamos».

Reformulación del asistente: implementar propuesta propia de inicialización local sobre cuenta ya registrada, sin ruta pública, sin contraseña en argumentos, serializada y reversible. Mantener asignación de representantes en otro incremento y no decidir suspensión de RES.

Secuencia real: especificación administracion-inicial.md, pruebas antes del módulo (ModuleNotFoundError), puerto de aplicación y adaptador SQL/comando. Primera prueba SQL: 8 pasan y 2 fallan porque las fixtures usaban Inactivo, estado rechazado por usuarios_estado_check. Se consultó migración 001: el estado real es Deshabilitado. Se corrigieron solo fixtures, sin reescribir migración ni ampliar estados. Después: 140 pruebas pasan con PostgreSQL, sin omisiones; Ruff y guard correctos.

El fallo era del dato sintético generado, no una revisión humana. Las bases temporales se crean con identificador aleatorio y se eliminan al terminar cada prueba; no se ejecutó el bootstrap sobre cuentas reales del usuario. Pruebas de concurrencia, repetición, administrador ya existente incluso deshabilitado, ausencia/inactividad y rollback. Sin métricas NFR, sin API de membresías todavía. Revisión independiente por Kelly pendiente.
