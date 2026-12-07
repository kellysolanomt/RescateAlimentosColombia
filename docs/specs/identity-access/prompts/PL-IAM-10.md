# PL-IAM-10 — Cuenta y sesiones ejecutables

Fecha: 2026-12-06. Codex, GPT-6 (variante no expuesta).

Solicitud literal: «de acuerdo», después de proponer verificar bibliotecas e implementar registro/sesiones.

Reformulación aplicada: entregar el primer incremento de cuenta y sesiones conforme a RF-IAM-01/02, conservando puertos y capas; probar antes de publicar. No resolver membresías ni suspensión unilateralmente, no incorporar secretos y verificar firma, sesión revocada y expiración exacta con reloj inyectado. Esta reformulación no se atribuye al usuario ni se presenta como exportación de OpenCode.

## Iteración y fallos observados

Se escribieron pruebas antes del módulo y se confirmó el fallo esperado por importación ausente. Tras implementar, las pruebas locales quedaron bloqueadas por Control de aplicaciones (extensión SQLAlchemy); también hubo un fallo de certificados PyPI. Son fallos del entorno, no hallazgos humanos de una regla de negocio rota.

La instrucción de ajuste fue ejecutar la misma suite y lock congelado en Docker Linux, usando las raíces públicas del sistema para TLS verificado y PostgreSQL 16 aislado, sin cambiar la política de Windows. Eso permitió ejecutar pruebas de efectos, persistencia y concurrencia reales.

## Resultado observado

Suite completa: 81 passed sin skips, incluido IAM (13 casos) y tres SQL. Ruff y formato correctos; guard 0 violaciones/2 avisos conocidos; RTM 0 errores/0 avisos; OpenAPI inicial válido. El aviso de TestClient/httpx se conserva identificado. Se comprobó además el operationId de las tres operaciones contra el contrato propuesto.

Persistencia: hash Argon2, correo normalizado único, sesiones revocables. JWT HS256 con algoritmo fijo, issuer/audience, claims obligatorios y fechas contrastadas con sesión y reloj de aplicación. No se delega la vigencia a un claim de rol ni al reloj de pruebas del cliente.

Límites: RF-IAM-01 no está completo sin organización; tampoco organizaciones/decisiones/autorización real ni pytest-bdd/Skill. AUTENTICACION=iam no hereda permisos fake: devuelve 503 en operaciones representadas hasta integrar US3. Los NFR no se midieron. No se atribuye revisión humana independiente ni aprobación a Kelly en esta iteración.
