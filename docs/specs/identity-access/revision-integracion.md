# Revisión de integración y CUM — Yeiner

Fecha: 2026-11-30 · Revisión local preparada, sin aprobación ni comentarios públicos enviados.
Base CUM d22f6c4, DON fabe48f, RES d7d64d3 e IAM f4a7512. PR de CUM: https://github.com/kellysolanomt/RescateAlimentosColombia/pull/1.

## Hallazgos que requieren ajuste de CUM

### R-CUM-01 — Contrato de fecha y plazo desalineado con DON (prioridad alta)

[Dominio CUM, LoteDeclarado y reglas](https://github.com/kellysolanomt/RescateAlimentosColombia/blob/d22f6c461d8c1878e1b572736b6ce0753ff7b058/docs/specs/compliance-traceability/domain.md#L100) usa solo fecha de vencimiento. DON define fechaLimite con tipos vencimiento/duracionMinima/estimada y plazoAprovechamiento. R-PRE-1/3 y ESC-CUM-08/09/11/12 todavía usan vencimiento genérico.

Ejemplo reproducible a nivel de spec: un lote con fechaLimite estimada no lleva una fecha de vencimiento equivalente; la alerta DON no aplica al tipo estimada. La regla CUM genérica puede advertir con una condición distinta o requerir un campo que el contrato DON no proporciona.

Solicitar a David alinear VO, reglas y escenarios con DON, conservando IDs y aclarando qué cambia por tipo. No decidir en IAM el tratamiento jurídico de cada fecha.

### R-CUM-02 — Se cuentan soportes como lotes (prioridad media)

[Dominio CUM, indicador](https://github.com/kellysolanomt/RescateAlimentosColombia/blob/d22f6c461d8c1878e1b572736b6ce0753ff7b058/docs/specs/compliance-traceability/domain.md#L136) define lotesRescatados como número de soportes emitidos. Con reservas parciales un lote puede producir dos entregas y dos soportes: 30 unidades repartidas en 10 y 20. La fórmula cuenta 2 “lotes”, aunque loteId sea el mismo.

Propuesta a David: si el nombre significa lotes únicos, contar loteId distinto con cantidad recibida positiva en el corte; si significa entregas, renombrar el indicador y acordarlo. Ampliar RF-CUM-06/ESC-CUM-13/RTM con dos soportes del mismo lote. La decisión no se aplica unilateralmente.

### R-CUM-03 — Publicación exactamente una vez no definida (prioridad media)

[ESC-CUM-25 a 27](https://github.com/kellysolanomt/RescateAlimentosColombia/blob/d22f6c461d8c1878e1b572736b6ce0753ff7b058/docs/specs/compliance-traceability/scenarios.feature#L144) exige publicar exactamente un evento SoporteDonacionEmitido. La propuesta de outbox e idempotencia protege creación lógica y soporte, pero por sí sola no impide una reentrega física tras caída entre publicar y marcar enviado.

Solicitar precisar si se cuenta un evento lógico durable con ID estable o una entrega física de mensaje; proponer deduplicación por ID en consumidores y escenario de caída del publicador de outbox. No rechazar los controles de idempotencia ya existentes, que son útiles.

## Observaciones de integración

- CUM sigue dejando peso y categorías pendientes de Kelly, aunque DON ya define pesoUnitarioKg y CAT-01 a 06. Actualizar referencias, no inventar categorías.
- RES ya recoge costoTransporte y aceptación de RN-12 al recibir; CUM refleja ese acuerdo. RES/DON coinciden ahora en consumo de asignación y faltante fuera del catálogo.
- IAM ofrece OrganizacionVerificada/OrganizacionSuspendida, y CUM los consume nominalmente. Falta acordar carga completa y eventos adicionales para decisiones/membresías.
- La foto histórica de datos de organización no se obtiene con una consulta tardía de valores actuales; acordar snapshot de RES o consulta versionada IAM antes de E2.
- Los NFR de IAM/DON/RES proponen recursos comparables; CUM conserva otro entorno. No presentar un ensayo global homogéneo todavía.
- Pérdida total y consecutivo requieren acuerdo explícito del equipo. Mantener visible la excepción a RN-11 y distinguir propuesta de decisión.

## Pendientes propios de IAM para Kelly

Criterios de donantes, evidencia/autoridad/vigencia de receptoras, gestión de membresías, perfil único y separación de funciones son propuestas por revisar. La consulta debe coordinarse con la operación frente a suspensión concurrente. No presentar esos pendientes como contratos implementables cerrados.

El hallazgo de [originalidad](../../research/originalidad.md) obliga a revisar los planes que describen EatCloud como exclusivamente pago. La contribución académica y su aceptabilidad requieren revisión del equipo.

## Resultado de revisión

Auditoría estructural y parser pasan en la copia temporal; persisten hallazgos semánticos. No recomiendo aprobar CUM sin respuesta a R-CUM-01 y acuerdo sobre R-CUM-02/03. Este documento prepara la revisión; no publica una solicitud de cambios ni modifica carpetas ajenas.
