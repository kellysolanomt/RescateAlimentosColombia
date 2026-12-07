# PL-IAM-09 — Contrato inicial y tareas

Fecha: 2026-12-06. Codex, GPT-6 (variante no expuesta).

Solicitud literal: «dale, sigue», después de compartir el usuario la conversación de equipo.

Reformulación aplicada: contrastar los permisos de RES con el fake y E1, preparar contrato HTTP verificable y tareas dependientes sin dar por acordadas políticas pendientes. No es un prompt adicional literal del usuario.

Observado: RES delega las cuatro acciones a IAM. AutorizacionFake exige VERIFICADA para toda acción no administrativa. Eso es comportamiento de un doble, no evidencia de acuerdo del equipo sobre continuidad bajo suspensión. Se conserva la aclaración, sin editar el fake ni RES.

Resultado: OpenAPI inicial limitado a usuario y sesiones; tasks con 20 tareas sin marcar implementación completada. Auditor E1: 36 requisitos, 129 escenarios, 0 errores/0 avisos. Prerrequisitos Spec Kit reconocen los artefactos. Validación OpenAPI especializada pendiente: el intérprete no dispone de YAML ni openapi-spec-validator. No afirmar validación de esquema ejecutada.

Revisión cruzada de artefactos: T001 bloquea código criptográfico por investigación pendiente; T002/T003 bloquean solo caminos administrativos e integración afectados. No se declara completado clarify ni listo el MVP entero. T011 exige ampliar OpenAPI antes de endpoints administrativos. No se generó código de producto.
