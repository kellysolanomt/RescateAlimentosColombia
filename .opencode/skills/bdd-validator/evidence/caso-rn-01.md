# Evidencia de validación incremental de RN-01

El cambio acordado precisa los criterios de verificación de la receptora. RES consume la decisión de IAM. Se usó una variante controlada de scenarios.feature que quitaba «Receptora sin verificación» y conservaba la etiqueta RN-01 en el escenario positivo.

| Versión | Esperado | Observado |
|---|---|---|
| Variante de prueba | Detectar escenario faltante y pérdida de cobertura negativa | Escenario ausente: Receptora sin verificación. RN-01: falta rechazo con saldo intacto |
| Versión corregida | Restituir rechazo con las 40 unidades intactas | 16 escenarios estructuralmente válidos y cero hallazgos en los controles aplicados |

La revisión comparó etiquetas, nombres, vínculos de la matriz y una aserción explícita de rechazo con saldo intacto. La cifra de 16 escenarios corresponde a la base histórica del ejercicio, anterior a ESC-RES-17 (disponibilidad mensual) y ESC-RES-18 (aceptación del aviso). Fue una verificación estática con expresiones regulares, previa a la implementación de pasos BDD.
