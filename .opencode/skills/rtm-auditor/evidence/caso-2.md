# Caso 2 — Defectos sembrados (prueba de regresión de la Skill)

- **Fecha:** 2026-11-29
- **Objetivo:** comprobar que la auditoría detecta cada tipo de inconsistencia, sin depender de que la especificación real tenga errores.
- **Método:** copia de `docs/specs/` y `docs/plan/propuesta.md` en un directorio temporal; se introducen 5 defectos conocidos y se ejecuta `audit_rtm.py --root <copia>`.

## Defectos sembrados (diff contra la especificación válida)

```diff
 scenarios.feature
-  @RF-CUM-02 @RN-08 @ESC-CUM-04
+  @RF-CUM-02 @RN-08 @ESC-CUM-02            # D1: ID de escenario duplicado
-  @RF-CUM-05 @RN-03 @ESC-CUM-12
+  @RF-CUM-05 @RN-03 @RN-13 @ESC-CUM-12     # D2: regla inexistente
-  @RF-CUM-06 @RN-11 @ESC-CUM-13
+  @RN-11 @ESC-CUM-13                       # D3: escenario sin requisito
 traceability.csv
-RF-CUM-03,...,RN-06;RN-07;RN-11;RN-12,...
+RF-CUM-03,...,RN-06;RN-07;RN-11,...       # D4: la RTM perdió una regla
+RF-CUM-08,...,ESC-CUM-19,...              # D5: fila sin requisito
```

## Esperado vs. observado

| Defecto | Esperado | Observado | ¿Detectado? |
|---|---|---|---|
| D1 | `ESC_DUPLICADO` | `ESC_DUPLICADO` en la línea 42 + 3 errores `RTM_ESCENARIO_*` en cascada (RF-CUM-01 y RF-CUM-02) | Sí, con ruido |
| D2 | `REGLA_INEXISTENTE` | `REGLA_INEXISTENTE: … usa RN-13` | Sí |
| D3 | `ESCENARIO_SIN_REQUISITO` y `REQUISITO_SIN_ESCENARIO` para RF-CUM-06 | Ambos + `RTM_ESCENARIO_INVALIDO` para RF-CUM-06 | Sí |
| D4 | `RTM_REGLAS_DIFIEREN` en RF-CUM-03 | `RTM ['RN-06','RN-07','RN-11'] vs requirements.md [… 'RN-12']` | Sí |
| D5 | `RTM_HUERFANA` | `La fila RF-CUM-08 no corresponde a ningún requisito` | Sí |

Resultado: 10 errores, código de salida 1. Los 5 defectos se detectaron y no hubo falsos negativos.

## Hallazgo sobre la Skill

D1 genera errores en cascada: el escenario duplicado "roba" el ID, y la RTM de **otro** requisito (RF-CUM-01) aparece como inválida aunque esa fila está bien. Un asistente que corrija los errores en el orden en que salen podría "arreglar" la fila correcta de RF-CUM-01 y crear una regresión. Corrección en `correcciones.md` (C-01).
