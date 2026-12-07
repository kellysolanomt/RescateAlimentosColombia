# Verificación de Reservas y logística

Desde la raíz del repositorio, con Python 3.12 y las dependencias del lockfile:

```powershell
uv sync --locked
uv run --locked pytest -q tests/reservations_logistics
```

Para incluir la prueba de persistencia, configurar `DATABASE_URL` con una instancia temporal exclusiva de PostgreSQL 16 antes de ejecutar pytest. La prueba de composición de RES con PostgreSQL valida su persistencia con los dobles configurados para los puertos del flujo. Para acreditar la integración entre contextos se requiere comprobar, en la misma ejecución, la identidad y autorización de IAM, la publicación y el inventario de DON, la reserva parcial, la recogida con código, la recepción y el expediente en CUM.

La prueba `test_flujo_http_y_contrato` contrasta las rutas de RES con el OpenAPI versionado. Para comparar dos archivos OpenAPI exportados, ejecutar `uv run --locked python skills/contract-checker/scripts/check_openapi.py docs/architecture/openapi/reservations-logistics.json <openapi-exportado.json> --prefix /reservas`.
