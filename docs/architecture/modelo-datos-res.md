# Modelo de datos de Reservas y logística (RES)

La [migración 001](../../src/rescate/reservations_logistics/adapters/persistence/migraciones/001_reservas.sql) define las dos tablas del [diagrama físico](modelo-datos-res.mmd).

| Tabla | Campos y restricciones |
|---|---|
| `res.reserva` | `id text` como clave primaria. `estado text`, `vence_en timestamptz` y `datos jsonb` obligatorios. El índice parcial `res_reserva_vencimiento` ordena por `vence_en, id` las reservas activas. |
| `res.reintento` | `alcance text` como clave primaria. `solicitud text` contiene la huella SHA-256 de la solicitud y `resultado jsonb` conserva el estado devuelto por la operación. Los tres campos son obligatorios. |

`datos` serializa la reserva con su lote, receptora, asignación de DON, cantidad, vencimiento, estado, hash del código y cantidades entregada y recibida cuando corresponda. La asignación contiene identificador, donante, unidad, ventana y plazo de aprovechamiento. Recogida y confirmación se representan mediante el estado y las cantidades del mismo registro. El costo, la versión aceptada del aviso y la novedad se incluyen en el evento de recepción. Las referencias externas son identificadores y se resuelven por puertos, sin claves foráneas entre esquemas.

El alcance de idempotencia serializa como texto JSON la terna organización, operación y clave. PostgreSQL toma un bloqueo asesor transaccional por alcance antes de consultar el reintento y bloquea la fila de reserva al leerla para una transición. El resultado guardado excluye el hash del código. El código en claro se devuelve una vez al crear la reserva.

Cada transición, el ajuste de inventario cuando aplica, el resultado de idempotencia cuando aplica y el evento se guardan en la misma unidad de trabajo. La bandeja de salida pertenece al esquema compartido. La expiración selecciona reservas activas vencidas y vuelve a comprobar su estado dentro de la transacción de cada reserva.

Trazabilidad con [RF-RES-01 a RF-RES-05](../specs/reservations-logistics/requirements.md), [ADR-003](adr/ADR-003.md) y [ADR-005](adr/ADR-005.md).
