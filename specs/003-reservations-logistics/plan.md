# Plan técnico de Reservas y logística

Este plan reconstruye el diseño del incremento ya implementado. El contexto expone sus rutas con FastAPI, mantiene las reglas en el dominio y aplicación, y usa PostgreSQL mediante el adaptador de persistencia. La composición recibe autorización e inventario mediante los puertos compartidos.

- **Principio I.** La [especificación](spec.md) conserva RF, RN, NFR y escenarios de E1. Las pruebas existentes se relacionan en [tareas](tasks.md). El mapeo no constituye ejecución de los archivos Gherkin.
- **Principios II a IV.** RES usa su paquete, migración y esquema propios. Los puertos, el modelo y las fronteras están en [contratos](contracts/api-y-eventos.md) y el [modelo físico](../../docs/architecture/modelo-datos-res.md).
- **Principios V a VII.** RES delega la prevalidación a su contexto propietario en el flujo integrado. Aplica errores comunes, cantidades decimales y eventos sin códigos de recogida. Las evidencias se registran en la [bitácora de RES](../../docs/specs/reservations-logistics/prompt-logbook.md).

La [ADR-003](../../docs/architecture/adr/ADR-003.md) fija los puertos y los eventos. La [ADR-005](../../docs/architecture/adr/ADR-005.md) fija el enfoque para concurrencia y recuperación. Los [pasos de verificación](quickstart.md) distinguen las pruebas de RES de la integración con adaptadores reales.
