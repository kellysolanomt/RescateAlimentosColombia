# Evidencias de Yeiner: índice y estado de las sesiones

Actualizado: 2026-12-08. Contexto IAM. Este archivo organiza evidencia ya versionada; **no es una exportación completa de una sesión** ni acredita por sí solo que se conserve el 100 % de las interacciones.

## Material disponible

| Evidencia | Qué contiene | Límite |
|---|---|---|
| [Bitácora IAM](../../specs/identity-access/prompt-logbook.md) | Herramienta/modelo declarado, iteración, fallos y validaciones | No es un transcript literal completo |
| [PL-IAM-16](../../specs/identity-access/prompts/PL-IAM-16.md) | Solicitud literal y generación de spec-to-tests | Diferencia texto del usuario de reformulación del asistente |
| [Evidencia de spec-to-tests](../../../skills/spec-to-tests/evidence/iam.md) | Cinco escenarios originales, prueba temporal de sensibilidad y resultados | Subconjunto BDD, sin revisión independiente atribuida |
| [PL-IAM-19](../../specs/identity-access/prompts/PL-IAM-19.md) | Reproducción y corrección de hallazgos humanos de #16 | Revisión del arreglo sigue en #19 |
| [PL-IAM-20](../../specs/identity-access/prompts/PL-IAM-20.md) | IAM con inventario real de la rama DON de Kelly | Prueba en copia aislada, no integración fusionada |

Las restantes entradas E1/E2 están en la carpeta [prompts](../../specs/identity-access/prompts/). Conservan el contenido que se registró en su momento: no se reconstruyen respuestas literales a partir de recuerdos ni resúmenes.

## Resultados que deben citarse por separado

| Estado probado | Resultado real | Alcance |
|---|---|---|
| IAM/RES/CUM de #16 | 223 pruebas con PostgreSQL | Inventario fake explícito |
| Correcciones de seguridad de #19 | 229 pruebas con PostgreSQL | Base develop + correcciones IAM |
| DON 823c351 + correcciones IAM 8aec9f7 | 101 pruebas IAM con PostgreSQL | Subconjunto IAM sobre DON real, en copia aislada |

No sumar estos números como pruebas distintas ni inferir de ellos mediciones NFR o flujo completo. Los nuevos resultados del contrato IAM–RES se registran en su rama/PR #20, dependiente del #19, no están fusionados por este índice.

## Exportaciones originales pendientes

En este cambio no se añade ningún archivo bruto exportado de la conversación. Sigue pendiente la decisión del equipo sobre formato, destino y alcance de las sesiones originales que se deben conservar para el informe. Cuando haya una exportación real, registrar herramienta que la emitió, fecha, sesión de origen y qué parte incluye; cualquier edición posterior debe quedar identificada y conservar la distinción con el original. No presentar esta bitácora ni una transcripción reconstruida como exportación nativa.

Este índice no cambia la política compartida de evidencia, la fecha de corte, la rama entregable-2 ni la responsabilidad de consolidación del informe. Revisión de la aportación IAM: Kelly.
