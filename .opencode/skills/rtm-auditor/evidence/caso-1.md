# Caso 1 — Auditoría del primer borrador de CUM

- **Fecha:** 2026-11-29
- **Entrada:** primer borrador de `docs/specs/compliance-traceability/` (10 requisitos, 18 escenarios, 10 filas en `traceability.csv`). Los demás contextos aún no tenían specs.
- **Comando:** `python .opencode/skills/rtm-auditor/scripts/audit_rtm.py`

## Esperado vs. observado

| | Esperado | Observado |
|---|---|---|
| Errores | 0: el borrador se escribió siguiendo las convenciones de `AGENTS.md` §4 | 0 |
| Avisos de cobertura de reglas en CUM | 0 | **2** (`REGLA_SIN_ESCENARIO`) |

Extracto del reporte:

```text
**Errores:** 0 · **Avisos:** 19
- AVISO REGLA_SIN_ESCENARIO: RF-CUM-05 declara RN-10, pero ninguno de sus escenarios lleva @RN-10
- AVISO REGLA_SIN_ESCENARIO: RF-CUM-07 declara RN-11, pero ninguno de sus escenarios lleva @RN-11
```

Los otros 17 avisos eran esperados: 3 contextos sin specs, 4 reglas (RN-01, 02, 04, 05) que pertenecen a esos contextos y 10 filas que aún no están en la RTM consolidada.

## Análisis

Ambos avisos eran **defectos reales** del borrador, no falsos positivos:

1. **RF-CUM-05** (*fallback*) declaraba RN-10, pero ESC-CUM-11 usaba un lote con vencimiento a 8 días, así que ningún escenario comprobaba que las reglas sigan advirtiendo los vencimientos cercanos cuando la IA no está. El requisito prometía algo que ningún criterio de aceptación verificaba.
2. **RF-CUM-07** (anulación) declaraba RN-11, y ESC-CUM-14 sí reemite el soporte, pero no llevaba la etiqueta: la RTM no podía mostrar esa relación.

## Corrección

- ESC-CUM-11: vencimiento cambiado a `2026-12-03` (2 días), paso nuevo `Y contiene un hallazgo "Advertencia" de la regla "R-PRE-3" asociada a "RN-10"` y etiqueta `@RN-10`.
- ESC-CUM-14: etiqueta `@RN-11` añadida.

Nueva ejecución: 0 errores y 0 avisos de cobertura en CUM; quedan solo los avisos esperados.
