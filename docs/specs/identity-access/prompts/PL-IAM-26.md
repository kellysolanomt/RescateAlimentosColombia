# PL-IAM-26 — Cierre integrado y aporte de limitaciones

Yeiner · Codex · GPT-6 (variante no expuesta) · 2026-12-08 COT.

Solicitud literal: «Todo lo que toque hacer, hazlo. Las integraciones, validaciones, con el equipo estamos sobretiempo. Por otro lado que ayude con el tema de limitaciones de IA».

Refinamiento del asistente: combinar develop y #26 sin cambiar producción de otro contexto; ejecutar la suite sobre PostgreSQL; convertir el recorrido puntual en una regresión reproducible de IAM con BD aislada; contrastar los límites de evidencia y producir texto de informe con casos reales, no afirmaciones generales sobre modelos.

La suite integrada anterior a la nueva regresión pasó 447 pruebas en 67,96 s, sin omisiones. La regresión PostgreSQL nueva pasó por separado (1 prueba, 9,29 s): DON publica diez unidades, RES crea dos reservas de dos; recoge una; IAM suspende la receptora; otra recogida y una nueva reserva reciben 403; recepción anterior cierra con 200; saldo 6/2/2; expediente CUM íntegro con eventos de recogida y recepción. Se elimina la BD temporal al terminar. Las organizaciones y miembros se siembran como fixtures solo en IAM; no se valida aquí su aprovisionamiento HTTP completo.

Ruff y formato correctos. Guard 0 violaciones/4 avisos conocidos. Auditor RTM 0 errores/16 avisos de consolidada pendiente: se mantienen visibles, sin sobrescribir archivos que consolida otro responsable. No se convierte la prueba secuencial en evidencia de concurrencia o NFR.

Se prepara limitaciones-ia-e2.md para David: errores compartidos por fixture/productor, firmas inventadas, permisos incompletos y deriva documental, con referencias RH-IAM y medidas aplicadas. No se reconstruye una exportación nativa de sesión ni se declara cumplimiento del 100 % de evidencia original.

Compose desde cero se intenta con proyecto aislado rescate-cierre, puertos 15432/18080 y credenciales sintéticas locales. Falla antes de construir/arrancar: Docker Desktop no resuelve auth.docker.io para autorizar la descarga de pgvector/pgvector:pg16. No se relaja TLS, no se sustituye la imagen compartida y no se acredita arranque limpio. El bloqueo es externo al recorrido funcional ejecutado con PostgreSQL 16 disponible.

Se agregan extractos literales de mensajes visibles de esta conversación, identificados como selección parcial sin herramientas; no como exportación completa. #26 y #27 ya habían sido fusionados por el equipo al ejecutar el cierre remoto; se confirma el estado sin duplicar merges.

Revisión editorial solicitada por Yeiner: «eso de qué no debe afirmarse en el inform no me gusta, para ese tipo de casos eres muy tibio. Qué más nos hace falta para terminar todo el trabajo». Se sustituye el bloque prescriptivo por «Resultados alcanzados y siguiente etapa», con logros y continuidad concretos. Se mantienen los resultados observados y las mediciones pendientes, sin atribuir ejecuciones inexistentes. Al revisar el plan se confirma que Yeiner consolida la sección 6 de limitaciones del equipo; David consolida la sección 5 de construcción/evidencias. El aporte IAM es una base, no el cierre de toda la sección 6.
