# PL-IAM-15 — Representantes con evidencia y auditoría local

2026-12-07 · Yeiner · Codex · GPT-6 (variante no expuesta).

Solicitud literal del turno: «si, entonces en lo que corresponde a mí sigamos».

Reformulación del asistente: concretar la propuesta IAM de asignación controlada con administrador ajeno, identidad y representación aceptadas del usuario exacto, motivo y versión; separar representación de verificación. Conservar decisiones de RES y eventos shared sin modificar.

Contrato previo: administracion-inicial.md antes de generar el servicio. Nueve casos previos fallaron por método aún ausente; tras implementar reglas puras/servicio/puertos/adaptadores, nueve casos pasan. No se atribuye el fallo TDD a revisión humana.

Se agregó HTTP con campos extra prohibidos y pruebas de autoasignación, escalamiento por rol y consulta del expediente tras alta. PostgreSQL: fallo inyectado después de escribir membresía/auditoría revierte ambos y la versión, luego reintento correcto conserva actor, representado y evidencias. Fixture SQL aislada y limpieza de registros propios.

Resultado completo: 151 pruebas pasan con PostgreSQL, sin omisiones; Ruff/formato correctos; OpenAPI administrativo y exportado válidos; guard 0 violaciones y 2 avisos conocidos. No hay nuevas dependencias, evento de catálogo ni cambios en contextos ajenos. La nueva RTM IAM requiere consolidación por su responsable; no modificar la consolidada sin autorización de su dueño.

Límites: revisión de Kelly pendiente. El flujo de evidencias existente impide agregar evidencia nueva en Verificada: preparar la representación inicial antes de verificar, no prometer gestión ampliada de miembros. Falta conexión Actor/autorizar hacia DON/RES, acuerdo de suspensión y Skill spec-to-tests. Sin BDD ejecutable todavía ni medición NFR.
