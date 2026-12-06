# Integración de Reservas y logística

La aplicación carga `composicion.py` y conecta Reservas con los puertos compartidos de autorización e inventario. La unidad de trabajo comparte la transacción con inventario y outbox. En PostgreSQL, Reservas usa el esquema `res` y serializa las escrituras por reserva y clave de idempotencia.

El primer `POST /reservas` responde 201 con el código de recogida y `Cache-Control: no-store`. El reintento con la misma clave y los mismos datos responde 200 sin el código. La reserva guarda el hash del código vigente, que se elimina al recoger, cancelar o expirar. Los resultados de reintento y los eventos excluyen el código y su hash. Las cantidades en las respuestas HTTP y los eventos serializados viajan como cadenas decimales.

## Validación

- `uv run pytest -q tests/reservations_logistics` verifica los casos de uso y el flujo HTTP en la aplicación compartida con autorización e inventario simulados.
- Con `DATABASE_URL` de una base de pruebas, `uv run pytest -q -m integracion` aplica las migraciones y verifica la persistencia y publicación del flujo de Reservas en PostgreSQL. El puerto de inventario sigue simulado en esa prueba.
- Las políticas provisionales del prototipo son hasta 30 minutos desde el inicio de la ventana o la creación si la ventana ya está abierta, con tope en el fin de la ventana y el plazo de aprovechamiento, revisión de vencimientos cada 60 segundos en lotes de hasta 100, y versión de aviso `v1`. Cada expiración comprueba nuevamente el estado dentro de su transacción.
- La prueba con Identidad y acceso, Donaciones e inventario y Cumplimiento y trazabilidad reales, y las mediciones de rendimiento y recuperación, quedan pendientes de integración.

### Caso de integración

1. Publicar un lote de 40 panes y reservar 30 como receptora verificada. El catálogo debe mostrar 10 disponibles.
2. Repetir la solicitud con la misma clave y contenido. Deben mantenerse el mismo identificador de reserva, el saldo de 10 y un solo evento lógico ReservaCreada.
3. Registrar la recogida con el código válido y 10 entregados. DON debe conservar 20 faltantes fuera del catálogo y RES debe registrar la recogida.
4. Confirmar la recepción de 10 panes con costo 0 COP y el aviso vigente. Verificar que CUM pueda consumir el evento sin duplicados lógicos cuando se reentregue.
5. Repetir una operación con un fallo controlado antes del commit. Verificar que no queden cambios parciales en la reserva, el inventario ni la bandeja de salida. Ejecutar también el caso de expiración de la tabla.
