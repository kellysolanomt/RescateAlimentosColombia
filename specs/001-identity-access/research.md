# Decisiones preliminares de diseño

Fecha: 2026-12-06. Fuentes del repositorio; no se ha investigado documentación externa de bibliotecas.

| Propuesta | Razón | Alternativa |
|---|---|---|
| JWT corto más sesión revocable persistida | Plan E2 y RF-IAM-02 | Token opaco más sesión es más simple; JWT sin sesión no satisface logout inmediato |
| Consultar usuario, membresía y organización actuales | I-IAM-02/08/09 | Claims persistentes pueden quedar obsoletos |
| Control de versión al decidir expediente | Evitar decisiones concurrentes sobre estado antiguo | Bloqueo de fila o actualización condicional, por verificar con SQL |
| Estado, decisión y evento en una UoW | RF-IAM-04/05 y outbox compartido | Publicar antes del commit genera hechos de transacciones revertidas |

No elegir biblioteca, algoritmo, claves ni parámetros de hash sin documentación primaria antes de implementar. Membresías, continuidad bajo suspensión y foto histórica siguen pendientes: investigación parcial, no cierre de Phase 0.
