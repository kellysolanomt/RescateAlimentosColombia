# Reservas y logística — código `RES`

Responsable: **Jose** · Revisor: **David**

Alcance: reservas y asignaciones, concurrencia e idempotencia, cancelaciones, recogida directa con código único y confirmación de entregas. El transportador queda fuera del MVP.

## Archivos esperados

| Archivo | Contenido |
|---|---|
| `domain.md` | Bounded Context, lenguaje ubicuo, agregados, entidades, value objects, invariantes y eventos de dominio. |
| `requirements.md` | RF-RES-NN y NFR-RES-NN (SDD); cada uno enlaza sus escenarios. |
| `scenarios.feature` | Escenarios Gherkin etiquetados con el ID del requisito (`@RF-RES-01`). |
| `*.mmd` | Diagrama de dominio y diagrama de proceso (Mermaid). |
| `traceability.csv` | RTM del módulo, mismas columnas que `../rtm.csv`. |
| `prompt-logbook.md` | Bitácora del módulo (plantilla en `../prompt-logbook.md`). |
