# PL-IAM-23 — Actualización tras integrar DON y cambiar base del contrato

2026-12-08 · Yeiner · Codex · GPT-6 (variante no expuesta).

Solicitud literal: «actualiza y dime qué nos hace falta», con docker-compose.yml adjunto.

Fetch: develop avanza a 6c2202f. Se comprueba que #19 (seguridad), #15 (CUM) y #22 (DON real) están fusionados; #20 sigue abierto sin revisiones y #21 aprobado pero abierto. Se integra origin/develop en feature/iam-res-contrato sin conflictos. Las adaptaciones IAM por la API pública de DON ya estaban en ese merge; no se reescriben.

Se cambia la base del PR #20 de feature/iam-cierre-e2 a develop y se actualiza su descripción, porque la dependencia #19 ya está fusionada. El diff frente a develop sigue conteniendo solo contrato y sus pruebas, no las correcciones de seguridad duplicadas. No se hace merge remoto.

Verificación de la integración completa de ramas: **445 pruebas pasan con PostgreSQL**, sin omisiones, usando --strict-markers; Ruff check/format correctos. Es la suite integrada, no prueba de que el recorrido HTTP con IAM real llegue hasta recepción: RES todavía no pasa receptora_id para recoger.

Pendientes confirmados por lectura:
- Jose revisa #20 y adapta el consumidor RES para aportar la receptora persistida; después ejecutar flujo completo IAM real.
- ADR-006 permanece Propuesto y con texto del primer incremento. La bitácora DON registra comentarios de Kelly: justificar JWT persistido frente a opaco, política de clave, tres transacciones por petición, administrador global sin organización, 422 y referencias ADR-001/007.
- docker-compose.yml no propaga IAM_JWT_KEY al servicio api; coordinación de configuración compartida pendiente. No publicar valor de clave ni fingir despliegue preparado.
- NFR IAM sin medición acreditada, evidencia de sesiones originales pendiente y tareas de cierre documental. El índice IAM no equivale a exportación completa.

No se alteran shared/bd.py, Docker Compose, ADR de otro contexto ni el objetivo de 503 en dos segundos. El archivo de planificación local no versionado se conserva.
