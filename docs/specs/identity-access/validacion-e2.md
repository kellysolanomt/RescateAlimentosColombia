# IAM E2 — incremento de cuenta y sesiones

Fecha: 2026-12-06. Rama: feature/identity-access-e2. No es el cierre del MVP.

## Cambios

POST /iam/usuarios, POST /iam/sesiones y DELETE /iam/sesiones/actual. Credenciales con Argon2, token firmado, sesión revocable y reloj inyectado. Persistencia en esquema iam con unicidad de correo; doble de memoria transaccional para pruebas. Sin autoasignación de rol, membresía ni verificación de organización.

El modo fake mantiene los permisos simulados existentes. El modo iam conserva cerradas las operaciones representadas con 503 iam_autorizacion_pendiente hasta entregar autorización real; iniciar sesión no habilita por sí solo DON/RES. En producción, sin IAM_JWT_KEY o sin PostgreSQL la composición falla al iniciar. En local/pruebas sin clave se usa una efímera por instancia. La clave debe inyectarse como variable de entorno; no está incluida en Compose en este incremento y no se versiona.

## Verificaciones ejecutadas

Las pruebas se escribieron antes del módulo y fallaron por importación ausente. Luego se ejecutaron en Linux con Python 3.12.16, imagen python:3.12-alpine, uv.lock congelado y PostgreSQL 16 en contenedor privado sin publicar puertos.

- Suite completa: 81 passed, sin skips, con DATABASE_URL de la BD temporal.
- IAM: 13 casos, incluidos tres SQL: unicidad concurrente, revocación que sobrevive a nueva instancia y rollback de sesión.
- Ruff check y format: correctos.
- hexagonal-guard: 0 violaciones, 2 avisos existentes (descubrimiento dinámico de main y tipo Connection bajo TYPE_CHECKING); ambos corresponden a mecanismos documentados en la base.
- Auditor RTM: 36 requisitos, 129 escenarios declarados; 0 errores/0 avisos.
- openapi-spec-validator: contrato inicial válido. No confundir validación del documento con conformidad exhaustiva de endpoints.
- Diagnósticos del editor: sin errores en archivos propios.

Hay un aviso de deprecación existente en TestClient/Starlette sobre httpx. No se cambió el stack del equipo por ese aviso.

## Límites de evidencia

No son 37 escenarios IAM ejecutados ni pruebas pytest-bdd todavía. Los nombres de tests remiten a RF/ESC, pero la Skill de cobertura y etiquetas BDD sigue pendiente. Los NFR no se midieron; no hay evidencia de disponibilidad mensual. No se probaron pérdida/recuperación de BD ni todos los posibles fallos de credenciales.

En Windows, Control de aplicaciones bloqueó el lanzador pytest y extensiones nativas de SQLAlchemy. No se desactivó la política; se usó Docker. PyPI dentro del contenedor requirió las raíces públicas del sistema para TLS verificado. No se persistieron esas raíces ni secretos en el repositorio.

## Siguientes incrementos

Clarificaciones administrativas, organizaciones/evidencias/decisiones, autorización vigente y composición definitiva, OpenAPI administrativo, Skill spec-to-tests e integración con los módulos reales. No presentar el primer incremento como IAM listo para producción.
