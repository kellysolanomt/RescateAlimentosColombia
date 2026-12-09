# Validación prevista de IAM

Este procedimiento se redactó antes del primer incremento. IAM ya es ejecutable; los pasos se conservan como guía de validación, no como afirmación de que todo esté pendiente. Consultar [estado de cierre y resultados](../../docs/specs/identity-access/validacion-e2.md) y [límites de evidencia](../../docs/specs/identity-access/limitaciones-ia-e2.md).

Recorrido reproducible con base PostgreSQL temporal (requiere DATABASE_URL de un servidor **de pruebas** y permisos CREATE/DROP DATABASE): `uv run pytest tests/identity_access/test_recorrido_postgres.py --strict-markers -q`. Crea una BD con prefijo iam_recorrido_ y UUID, y la elimina en finally. No usar credenciales ni servidor de producción. Prepara organizaciones verificadas como fixtures y recorre las APIs públicas de DON/RES/IAM/CUM; no certifica el alta administrativa completa, NFR ni suspensión concurrente.

1. Completar aclaraciones, verificar bibliotecas, revisar ADR-006 y generar tasks/analyze antes del código.
2. Implementar con dependencias declaradas; preparar administradores y representantes sintéticos mediante el procedimiento acordado, sin secretos versionados.
3. Ejecutar Ruff check/format, pytest y guard hexagonal exigidos por la constitución. SQL requiere DATABASE_URL y marca integracion.
4. Registrar, autenticar y solicitar organización; comprobar que Pendiente no publica/reserva.
5. Aprobar con administrador ajeno y evidencias; comprobar decisión/estado/outbox en PostgreSQL. Versión antigua: 409 sin evento duplicado.
6. Suspender y reevaluar con sesión anterior: denegación; logout: rechazo inmediato; expiración: rechazo al límite exacto.
7. Inyectar fallo de evento: rollback. Caída de BD: indisponibilidad sin permiso. La carrera concurrente requiere acuerdo y prueba de integración.

Registrar resultados y entorno reales al ejecutar. Las pruebas con dobles no demuestran persistencia/integración; los NFR requieren el método de E1.
