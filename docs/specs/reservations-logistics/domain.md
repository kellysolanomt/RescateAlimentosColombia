# DDD de Reservas y logística

RES coordina el compromiso de unidades de un lote, la recogida directa por la organización receptora y su confirmación. DON mantiene la elegibilidad y disponibilidad del lote. IAM verifica identidad, rol y organización. CUM consume los hechos auditables y genera el soporte de la entrega cerrada.

| Término | Significado en RES |
|---|---|
| Reserva | Compromiso sobre una cantidad del lote para una receptora hasta un instante de expiración. |
| Asignación | Referencia al compromiso de inventario registrado por DON para la reserva. |
| Recogida | Entrega física directa registrada por el donante mediante el código de la reserva. |
| Confirmación de recepción | Registro de la cantidad efectivamente recibida, realizado por la receptora titular. |
| Novedad | Diferencia o incidente documentado durante la recepción. |

## Agregado Reserva

La raíz Reserva identifica lote, organización receptora, donante y asignación. Es dueña de las entidades Recogida y ConfirmaciónRecepción, cada una con identidad propia y cardinalidad máxima de uno por reserva. Sus objetos de valor son Cantidad (valor y unidad), VentanaRecogida (inicio incluido, fin excluido), CódigoRecogida (asociado a una reserva y de un uso) y Novedad (tipo y descripción). Los instantes se comparan en UTC.

- Una reserva activa puede pasar a recogida, cancelada o expirada. Solo una recogida registrada puede pasar a cerrada. Cerrada, cancelada y expirada son estados finales.
- Una reserva que alcanza su vencimiento ya no admite recogida. La confirmación de recepción requiere una recogida válida previa y puede registrarse después de la ventana de recogida.
- La cantidad recogida, registrada por el donante, es positiva y no supera la reservada. Si es inferior, se registra el faltante frente a la reserva. DON (Donaciones e inventario) cierra la asignación por la cantidad comprometida. Registra la cantidad entregada como consumida y acumula la diferencia en cantidadFaltante (I-LOT-9 de DON, opción B acordada el 30 de noviembre). La diferencia queda fuera del catálogo y del indicador de desperdicio. La cantidad recibida puede ser menor si existe una novedad. El faltante posterior a la recogida no regresa al catálogo.
- La transición de recogida consume la asignación y el código. Una carrera entre recogida, cancelación y expiración deja una sola transición efectiva. La fecha se verifica al decidir la transición dentro de la transacción.
- Cambios de estado y cantidad generan un hecho auditable con identificador estable, actor o proceso, instante, reserva, lote, organizaciones y cantidades aplicables. Los códigos quedan fuera de los hechos auditables.

## Contratos propuestos para revisión del equipo

| Contexto | Intercambio | Consistencia |
|---|---|---|
| IAM | Identidad, rol, organización y condición de verificación vigente al reservar | Ante estado desconocido se rechaza la operación sin comprometer inventario. IAM evalúa los criterios de RN-01. |
| DON | Reservar, liberar o consumir una asignación de un lote. Al recoger, RES llama a consumir(asignacionId, cantidadEntregada) dentro de la misma transacción PostgreSQL que registra la recogida. La operación devuelve cantidad, unidad y referencia estable. | RES y DON comparten una transacción PostgreSQL en el monolito. DON valida elegibilidad, ventana y saldo al comprometer inventario. El saldo ofrecido de un lote inelegible es cero. |
| CUM | ReservaCreada, ReservaCancelada, ReservaExpirada, RecogidaRegistrada (incluye cantidad entregada y cantidad faltante) y RecepcionConfirmada (cantidades, novedades, costoTransporte en COP y avisoResponsabilidad con versión, identidad y fecha de aceptación) | Registro del hecho en la misma transacción. CUM deduplica por ID de evento y genera el soporte según RN-11. |

La reserva recibe un instante de expiración que no supera el cierre de la ventana ni el plazo de aprovechamiento. **Pendiente de acuerdo:** duración por defecto de la reserva y política de emisión del código. Los escenarios usan instantes concretos para verificar el comportamiento sin depender de valores por defecto.

Fuente interna: `docs/plan/propuesta.md`, §§4–8, y `docs/plan/ajustes-2026-11-29.md`.
