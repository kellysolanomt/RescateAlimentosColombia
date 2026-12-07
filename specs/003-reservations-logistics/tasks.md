# Tareas y verificación de Reservas y logística

Las tareas marcadas como completadas describen funcionalidad existente. La columna de evidencia identifica pruebas relevantes por requisito y no implica cobertura individual de todos los escenarios de E1.

| Estado | Alcance | Evidencia en tests/reservations_logistics |
|---|---|---|
| Implementado | RF-RES-01 · autorización y reserva parcial | `test_reserva_parcial_y_reintento`, `test_autorizacion_precede_al_compromiso` |
| Implementado | RF-RES-02 · concurrencia e idempotencia | `test_concurrencia_no_sobrevende`, `test_reserva_parcial_y_reintento` |
| Implementado | RF-RES-03 · cancelación y expiración | `test_libera_una_sola_vez`, `test_expiracion_por_lotes_respeta_limite_y_reintento` |
| Implementado | RF-RES-04 · recogida, código y faltante | `test_recogida_parcial_y_recepcion_idempotente`, `test_codigo_de_otra_reserva_no_modifica_ninguna`, `test_recogida_si_la_ventana_abre_dos_horas_despues` |
| Implementado | RF-RES-05 · recepción y novedad | `test_recogida_parcial_y_recepcion_idempotente`, `test_rechazos_en_recogida_y_recepcion`, `test_flujo_http_y_contrato` |
| Pendiente | Acordar cómo autorizar recogida y recepción si se suspende una organización con una reserva existente | Revisión IAM/RES según PR #16 y prueba del comportamiento acordado |
| Pendiente | Verificar flujo con autorización e inventario reales, PostgreSQL y consulta de auditoría | Registrar commit, configuración y resultado de la prueba integrada |
| Pendiente de medición | NFR-RES-01 y NFR-RES-02 | Ejecutar mediciones según los escenarios de rendimiento y disponibilidad de E1 |
