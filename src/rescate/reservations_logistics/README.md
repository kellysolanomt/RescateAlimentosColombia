# Integración de Reservas y logística

El módulo expone ServicioReservas y el router crear_router(servicio, obtener_actor). El router admite el proveedor de identidad de la aplicación mediante una dependencia. Los errores del núcleo se traducen a estados HTTP y los errores de infraestructura se propagan al manejador compartido.

## Adaptación a la base compartida

- La unidad de trabajo de RES debe envolver el adaptador de repositorio, el puerto DON y la bandeja de salida en la misma transacción. El adaptador debe serializar la lectura de la reserva para escritura y la adquisición de la clave de idempotencia aunque todavía no exista un resultado.
- El puerto de inventario aporta titular, unidad y vigencias junto con la referencia de asignación. Su liberación decide cómo afecta al saldo según la vigencia del lote. El adaptador de repositorio debe traducir una reserva inexistente a ErrorReserva("reserva_no_encontrada").
- El adaptador de eventos traduce el diccionario interno al sobre y a los tipos acordados. Debe preservar idEvento en las reentregas y serializar los Decimal según el catálogo.
- IAM aporta el actor autenticado y la política de autorización por operación. La expiración es un caso de uso interno que requiere un proceso de ejecución. La duración, distribución segura y almacenamiento del código, y la versión vigente del aviso requieren la política acordada antes de instalar el adaptador real.

## Verificación local

Desde la raíz, configurar PYTHONPATH=src y ejecutar python -m pytest -q tests/reservations_logistics. La unidad de trabajo de prueba simula exclusión mutua y reversión. Con FastAPI y httpx disponibles, la prueba HTTP monta el router con identidad e inventario simulados y compara las rutas y los campos obligatorios de entrada del OpenAPI exportado. Falta verificar el contrato completo en la aplicación compartida, PostgreSQL, la reentrega real y las metas de rendimiento y recuperación.

## Expiración por lotes

El planificador puede invocar expirar_lote(buscar_vencidas, limite). El adaptador consulta IDs de reservas activas vencidas hasta el corte indicado, con orden estable por vencimiento e identificador. Cada candidata se revalida y se procesa en su propia transacción. Si una operación falla, el planificador puede reintentar el lote y las expiraciones ya confirmadas conservan su efecto. Queda pendiente conectar la consulta a PostgreSQL y configurar la frecuencia en la aplicación compartida.


## Orden de conexión y criterios de aceptación

| Frontera | Qué conectar | Qué comprobar |
|---|---|---|
| Identidad y acceso (IAM) | Pasar la dependencia de autenticación y la autorización al construir el servicio y el router. | Una receptora sin habilitación recibe un rechazo antes de comprometer inventario. Solo el donante titular registra la recogida y solo la receptora titular confirma la recepción. |
| Donaciones e inventario (DON) y PostgreSQL | Adaptar comprometer, liberar y consumir a la unidad de trabajo común. Persistir la reserva y el resultado de idempotencia en la misma transacción. | Con dos solicitudes concurrentes de 7 para un lote de 10, se acepta una sola. Repetir la clave con los mismos datos retorna el resultado previo. Cambiar los datos con esa clave produce un conflicto. |
| Cumplimiento y trazabilidad (CUM) | Encolar los hechos mediante la bandeja de salida compartida y mapear el formato interno al catálogo acordado. | RecogidaRegistrada conserva las cantidades entregada y faltante. RecepcionConfirmada conserva cantidades, novedades, costo de transporte y aceptación del aviso. Una reentrega conserva idEvento. |
| Expiración | Invocar expirar_lote con la búsqueda PostgreSQL de candidatas. | Una reserva vencida libera inventario una sola vez aunque el proceso se repita. Una recogida fuera de plazo deja intactos el saldo y los eventos. |

### Caso de integración

1. Publicar un lote de 40 panes y reservar 30 como receptora verificada. El catálogo debe mostrar 10 disponibles.
2. Repetir la solicitud con la misma clave y contenido. Deben mantenerse el mismo identificador de reserva, el saldo de 10 y un solo evento lógico ReservaCreada.
3. Registrar la recogida con el código válido y 10 entregados. DON debe conservar 20 faltantes fuera del catálogo y RES debe registrar la recogida.
4. Confirmar la recepción de 10 panes con costo 0 COP y el aviso vigente. Verificar que CUM pueda consumir el evento sin duplicados lógicos cuando se reentregue.
5. Repetir una operación con un fallo controlado antes del commit. Verificar que no queden cambios parciales en la reserva, el inventario ni la bandeja de salida. Ejecutar también el caso de expiración de la tabla.

Antes de activar el flujo real, confirmar con el equipo cómo se entrega el código a la receptora, cómo se persiste su verificador, la duración de la reserva y la frecuencia de expiración. La ejecución local usa políticas y dependencias de prueba. Para el informe, la corrección de condicionesConfirmadas y sus resultados quedaron en skills/contract-checker/evidence/condiciones-recogida.md, a disposición del equipo para revisión humana.
