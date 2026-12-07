# Contratos de Reservas y logística

El [OpenAPI publicado en el repositorio](../../../docs/architecture/openapi/reservations-logistics.json) define solicitudes, respuestas y errores. Las operaciones requieren identidad y `Idempotency-Key`.

| Operación | Ruta POST | Resultado |
|---|---|---|
| Crear | `/reservas` | 201 con código inicial y `Cache-Control: no-store`. El reintento devuelve 200 sin código. |
| Cancelar | `/reservas/{reservaId}/cancelaciones` | 200 con la reserva cancelada. |
| Recoger | `/reservas/{reservaId}/recogidas` | 200 con el estado de recogida y las cantidades. |
| Confirmar | `/reservas/{reservaId}/confirmaciones` | 200 con el estado cerrado y la cantidad recibida. |

La expiración es un caso de uso interno. Los cambios de RES notifican creación, cancelación, expiración, recogida y recepción a través del outbox. Los nombres y las cargas son los del [catálogo de eventos y contratos de frontera](../../../docs/architecture/contratos-frontera.md). El código de recogida queda fuera del evento y del resultado guardado para reintentos.
