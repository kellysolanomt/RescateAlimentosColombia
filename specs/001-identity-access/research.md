# Decisiones preliminares de diseño

Fecha: 2026-12-06. Fuentes del repositorio; no se ha investigado documentación externa de bibliotecas.

| Propuesta | Razón | Alternativa |
|---|---|---|
| JWT corto más sesión revocable persistida | Plan E2 y RF-IAM-02 | Token opaco más sesión es más simple; JWT sin sesión no satisface logout inmediato |
| Consultar usuario, membresía y organización actuales | I-IAM-02/08/09 | Claims persistentes pueden quedar obsoletos |
| Control de versión al decidir expediente | Evitar decisiones concurrentes sobre estado antiguo | Bloqueo de fila o actualización condicional, por verificar con SQL |
| Estado, decisión y evento en una UoW | RF-IAM-04/05 y outbox compartido | Publicar antes del commit genera hechos de transacciones revertidas |

## Decisiones verificadas para el primer incremento

Consulta: 2026-12-06. [FastAPI, seguridad y JWT](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/) documenta pwdlib/Argon2 y PyJWT. [PyJWT, uso](https://pyjwt.readthedocs.io/en/stable/usage.html) documenta encode/decode con algoritmo permitido explícito, issuer y audience. Dependencias fijadas: pwdlib 0.3.1 con Argon2, PyJWT 2.15.1 (ver uv.lock). Se usa PasswordHash.recommended(), no un algoritmo propio.

Para el monolito, HS256 fijo, clave externa IAM_JWT_KEY de al menos 32 bytes (generar aleatoriamente; la longitud no demuestra entropía). El token lleva usuario, sesión, emisión, expiración, issuer y audience. La aplicación contrasta las fechas firmadas con la sesión persistida y usa el reloj inyectado para comprobar vigencia, incluyendo el límite exacto. La verificación temporal se realiza allí, no en un segundo reloj oculto de la biblioteca.

En local/pruebas, sin clave se genera una efímera por instancia; reiniciar invalida tokens. En producción se exige clave configurada y PostgreSQL. Rotación y múltiples claves quedan fuera del primer incremento. Membresías, continuidad bajo suspensión y foto histórica siguen pendientes: no se declara cerrado todo Phase 0.
