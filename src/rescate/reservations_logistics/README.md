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
