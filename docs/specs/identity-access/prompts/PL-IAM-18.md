# PL-IAM-18 — Actor autenticado y consumidores reales

2026-12-07 · Yeiner · Codex · GPT-6 (variante no expuesta).

Solicitud literal: «Listo, continuemos con lo que nos hace falta».

Reformulación del asistente: completar Actor desde sesión y representación persistidas, conectar puerto real por composición, ignorar cabeceras fake, probar consumidores RES/CUM sin cerrar suspensión pendiente. Contrato y análisis previos en actor-integration.md sobre eeced4a.

Iteraciones reales:

1. Pruebas previas fallan en fixture: se generó `donante=` para agregar_lote, pero firma real usa donante_id. Se consultó código y corrigió fixture; se alineó también el reloj del inventario con el inyectado de IAM/RES. No modificar shared para acomodar una API inventada.
2. Seis pruebas fallan con el 503 previo iam_autorizacion_pendiente; se implementan ResolverActor, adaptador HTTP de dependencia y conexión real solo en modo iam.
3. Siete pruebas pasan y una falla: consulta de expediente de prevalidación devolvía 404. CUM no incluye PrevalidacionCompletada en TIPOS_AUDITABLES ni prevalidacionId en referencias. La expectativa de la prueba era falsa. Se crea una reserva real, se publica outbox y se consulta su ReservaCreada auditada. Sin tocar CUM ni extender el catálogo.
4. Prueba SQL con nueva sesión, administrador global y baja de membresía reflejada por ResolverActor. Prueba de producción rechaza autenticación fake. Conservadas pruebas antiguas de modo fake para desarrollo.
5. Resultado: **223 pruebas pasan con PostgreSQL**, sin omisiones, usando --strict-markers. Ruff/formato correctos; guard 0 violaciones y cuatro avisos conocidos revisados.

Sin integración de DON real ni política de recogida/recepción bajo suspensión. No hay mediciones NFR ni prueba de Gemini con clave. Es una integración parcial revisable; T003/T016/T017 completo/T020 siguen abiertos. No atribuir revisión independiente de Kelly a esta ejecución.
