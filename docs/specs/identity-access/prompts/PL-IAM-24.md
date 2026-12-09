# PL-IAM-24 — ADR vigente y propagación de clave en Compose

2026-12-08 · Yeiner · Codex · GPT-6 (variante no expuesta).

Solicitud literal: «ok, continua», con docker-compose.yml adjunto, después del estado de pendientes.

Refinamiento operativo del asistente: contrastar ADR-006 con composición, seguridad y resolución de Actor actuales; corregir afirmaciones del primer incremento sin ratificar decisiones del equipo ni presentar pruebas funcionales como mediciones NFR. Separar documentación y configuración en commits sobre develop, sin incorporar el contrato pendiente del PR #20.

Se documentan la justificación limitada de JWT persistido frente a token opaco, tres transacciones por petición de negocio protegida, administrador global sin organización, respuesta 422 y gestión de clave. No se implementa rotación gradual ni se declara resuelta la carrera de suspensión con RES.

Compose propaga IAM_JWT_KEY al servicio api; .env.example explica el mínimo de 32 bytes y el efecto de la clave efímera. El valor de ejemplo permanece vacío. No se leen ni imprimen secretos de .env y no se cambia el modo fake predeterminado del equipo.

La validación de este incremento comprueba el modelo Compose con un archivo de entorno temporal vacío y una clave sintética suministrada al proceso, sin desplegar servicios. No es una prueba de arranque desde cero ni de rendimiento.
