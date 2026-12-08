# Validación prevista de IAM

Diseño: no acredita un IAM ejecutable.

1. Completar aclaraciones, verificar bibliotecas, revisar ADR-006 y generar tasks/analyze antes del código.
2. Implementar con dependencias declaradas; preparar administradores y representantes sintéticos mediante el procedimiento acordado, sin secretos versionados.
3. Ejecutar Ruff check/format, pytest y guard hexagonal exigidos por la constitución. SQL requiere DATABASE_URL y marca integracion.
4. Registrar, autenticar y solicitar organización; comprobar que Pendiente no publica/reserva.
5. Aprobar con administrador ajeno y evidencias; comprobar decisión/estado/outbox en PostgreSQL. Versión antigua: 409 sin evento duplicado.
6. Suspender y reevaluar con sesión anterior: denegación; logout: rechazo inmediato; expiración: rechazo al límite exacto.
7. Inyectar fallo de evento: rollback. Caída de BD: indisponibilidad sin permiso. La carrera concurrente requiere acuerdo y prueba de integración.

Registrar resultados y entorno reales al ejecutar. Las pruebas con dobles no demuestran persistencia/integración; los NFR requieren el método de E1.
