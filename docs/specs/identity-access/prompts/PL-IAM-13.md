# PL-IAM-13 — Autorización vigente sobre repositorios reales

Fecha: 2026-12-07. Herramienta: Codex. Modelo: GPT-6 (variante no expuesta). Responsable: Yeiner.

## Solicitud literal

> Antes de continuar, actualiza repositorio, y mira si hay algun comentario que i plique trabajo, luego de eso continúa

## Reformulación operativa del asistente

Consultar referencias, comentarios y revisiones. Preservar decisiones abiertas. Especificar y probar PUBLICAR/RESERVAR/ADMINISTRAR con datos actuales, sin copiar el fake como política de recogida/recepción. Validar SQL antes de afirmar compatibilidad.

## Iteración y fallo observado

1. Fetch: avanzaron ramas CUM y DON SDD; develop sigue en ba424fc, ya contenido en IAM. El conector GitHub no inició; se consultó con gh, sin publicaciones nuevas. PR #13 conserva el cambio documental solicitado; sin nuevas solicitudes para IAM.
2. Especificación previa en authorization-increment.md; prueba previa falla por ModuleNotFoundError del módulo aún inexistente. Esto prueba secuencia, no revisión humana.
3. Tras generar el servicio pasan 19 casos en memoria.
4. La nueva prueba SQL esperaba PERMITIDO y recibió DENEGADO/PERFIL_INCOMPATIBLE: servicio y fixture usaban Donante/Receptora; SQL guarda DONANTE/RECEPTORA. Refinamiento: comparar formato canónico del contrato y corregir fixture, conservando el caso SQL.
5. Resultado: 130 pruebas con PostgreSQL, Ruff/formato correctos, guard 0 violaciones y 2 avisos conocidos. Sin dependencias nuevas ni cambios en shared/composición/contextos ajenos.

## Límites

Proveedor Actor HTTP real pendiente; composición mantiene el 503 existente. Fallo NoDisponible inyectado no acredita tiempo de caída/recuperación SQL. Sin mediciones NFR, carrera evaluación-operación ni BDD ejecutable. Se consultó al usuario la política administrativa: la consulta no equivale a aprobación. Detección automática del defecto, revisión humana pendiente.
