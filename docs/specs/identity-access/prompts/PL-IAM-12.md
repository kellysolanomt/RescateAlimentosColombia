# PL-IAM-12 — Expedientes durables y API

Fecha: 2026-12-06. Codex, GPT-6 (variante no expuesta).

Solicitud literal: «ok, sigue».

Reformulación aplicada: conectar el núcleo de organizaciones con repositorios, UoW y HTTP autenticado; no autoasignar membresías, no resolver bootstrap ni suspensión de operaciones existentes, y no usar identidad de cabeceras fake. No es otro mensaje del usuario ni una exportación de OpenCode.

## Iteraciones reales

Pruebas de expedientes primero: fallo esperado por módulo ausente. Después se implementaron contrato, aplicación, repositorios y migración. La prueba test_admin_miembro_no_revisa_su_propia_evidencia falló con DID NOT RAISE NoAutorizado: el servicio impedía aprobar la organización propia, pero permitía aceptar sus evidencias. Refinamiento del asistente: comprobar el conflicto también al consignar un resultado documental distinto de Pendiente. La prueba pasa tras corregirlo.

La revisión del contrato detectó que detalles del error común puede ser lista, mientras el OpenAPI inicial solo admitía objeto. Se amplió y los routers documentan ErrorRespuesta para describir el manejador común en vez del HTTPValidationError por defecto.

## Resultado observado

110 pruebas con PostgreSQL 16 pasan sin skips; IAM tiene 42 casos, siete SQL. Ruff/formato correctos, tres OpenAPI válidos, guard 0 violaciones/2 avisos, RTM 0 errores/0 avisos; editor sin errores. La detección fue automática con Codex, sin atribuir revisión humana independiente.

Fixtures de administradores y miembros no son altas operativas aprobadas. Sigue pendiente la autorización de DON/RES, que permanece cerrada con 503 en modo iam. No hay NFR medidos ni cobertura completa de los 37 escenarios con pytest-bdd.
