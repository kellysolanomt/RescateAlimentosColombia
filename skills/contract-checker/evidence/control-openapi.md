# Control de regresión del contrato HTTP de RES

Base: `docs/architecture/openapi/reservations-logistics.json` del commit `8d213a8`.

1. Copiar el contrato base a un archivo temporal y compararlo con el original.
2. En la copia, agregar a `paths` la entrada `"/reservas/diagnostico": {"post": {}}`.
3. En la misma copia, retirar `costoTransporte` de `components.schemas.ConfirmarRecepcion.required`. Mantener la propiedad en el esquema para comprobar que se detecta la pérdida de obligatoriedad.
4. Repetir la comparación.

```text
python skills/contract-checker/scripts/check_openapi.py docs/architecture/openapi/reservations-logistics.json copia.json --prefix /reservas
```

| Entrada | Resultado esperado | Resultado observado |
|---|---|---|
| Copia intacta | 0 diferencias y salida 0 | 0 diferencias y salida 0 |
| Copia modificada | Operación inesperada y costo obligatorio faltante. Salida 1 | POST /reservas/diagnostico inesperada y costoTransporte obligatorio faltante en POST /reservas/{reservaId}/confirmaciones. Dos diferencias y salida 1. |

Los cambios fueron introducidos deliberadamente en una copia temporal para comprobar el detector. Queda pendiente contrastar un OpenAPI exportado por el prototipo y comprobar el catálogo y los mensajes reales de eventos. El script cubre operaciones HTTP y campos obligatorios de primer nivel en cuerpos JSON. Los demás controles se ejecutan siguiendo SKILL.md.
