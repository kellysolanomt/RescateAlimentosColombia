# Modelo de datos propuesto para Reservas y logística (RES)

El [diagrama entidad-relación](modelo-datos-res.mmd) describe el esquema lógico propuesto `res`. Los nombres y tipos definitivos se ajustarán a las convenciones de las migraciones compartidas. Las referencias a lotes, asignaciones y organizaciones se resuelven mediante los puertos de Donaciones e inventario (DON) e Identidad y acceso (IAM), sin claves foráneas entre esquemas.

| Entidad | Restricciones y uso |
|---|---|
| Reserva | Una asignación por reserva, cantidad positiva y vencimiento hasta el fin de la ventana y el plazo de aprovechamiento. Índice de activas por `vence_en` para seleccionar reservas por expirar. |
| Recogida | Máximo una por reserva. Cantidad positiva y hasta la cantidad reservada. La diferencia se calcula en RES y se registra como faltante del lote en DON. |
| Confirmación | Máximo una por reserva y requiere recogida previa. Cantidad entre cero y la recogida, costo no negativo y aceptación del aviso con versión, autor y fecha. Si la cantidad difiere de lo recogido, es obligatoria una novedad. |
| Resultado de operación | Clave única compuesta por organización, operación y clave de idempotencia. Guarda la huella de la solicitud y el resultado original para responder al reintento incluso si cambió el estado de la reserva. La respuesta persistida excluye el código de recogida. |

La recogida, el movimiento en DON, el resultado de idempotencia y el evento se guardan en una sola transacción. La bandeja de salida pertenece a la base compartida. Las cantidades que dependen de más de un registro se verifican dentro de la transacción, con la reserva bloqueada al aplicar su transición.

El verificador del código representa el diseño previsto de persistencia. La emisión y entrega del código, su almacenamiento definitivo y la duración por defecto requieren acuerdo del equipo. El núcleo actual usa un código en memoria para las pruebas.

**Trazabilidad.** RF-RES-01 a RF-RES-05 y ADR-003/005. Las pruebas con almacenamiento en memoria validan el comportamiento del núcleo. La migración, las restricciones de PostgreSQL y el ciclo de expiración siguen pendientes de la integración.
