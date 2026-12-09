# Limitaciones de IA observadas — aporte IAM para E2

Responsable: Yeiner. Herramienta: Codex; modelo reportado en la sesión: GPT-6 (variante no expuesta). Fecha de elaboración: 2026-12-08 COT. Este documento es un insumo para la consolidación de David y el informe externo, no una evaluación estadística de modelos.

## Texto propuesto para el informe

En IAM, generar código y pruebas con IA permitió producir incrementos verificables, pero no eliminó errores de reglas ni de integración. Un caso especialmente relevante fue una prueba en memoria que usaba la misma representación incorrecta de roles que la implementación: ambos coincidían entre sí, pero no con los valores persistidos en PostgreSQL. Los casos unitarios pasaron y la integración SQL detectó el defecto. Por ello, una suite generada junto con el código no constituye una validación independiente suficiente.

También aparecieron supuestos inventados sobre firmas de helpers y eventos que otros contextos auditaban. La corrección requirió consultar el código y los contratos efectivos, no cambiar el producto para satisfacer una expectativa incorrecta. La revisión cruzada encontró además dos fallos de permisos: el administrador global llegaba a una consulta UUID con organización vacía, y el solicitante de una organización podía revisar su propio expediente si no tenía membresía. Estas omisiones muestran que una descripción general de seguridad no garantiza cubrir todas las rutas de autorización.

La mitigación combinó contratos explícitos, escenarios negativos, PostgreSQL real, pruebas de regresión y revisión de compañeros. Las Skills deterministas ayudaron a revisar fronteras y trazabilidad, pero no sustituyen el juicio semántico: una herramienta generada por IA también puede omitir casos y producir falsos positivos. Finalmente, los resultados funcionales no prueban latencia, disponibilidad mensual, comportamiento concurrente ni calidad de Gemini en operación. Esos límites se mantienen como pendientes explícitos, evitando convertir una respuesta convincente de la IA en una afirmación de cumplimiento no medida.

## Casos y trazabilidad

| Limitación observada | Evidencia concreta | Detección/corrección | Límite de la conclusión |
|---|---|---|---|
| Código y fixture compartían el mismo supuesto incorrecto | RH-IAM-02: Donante/Receptora frente a DONANTE/RECEPTORA | 19 casos en memoria pasaron; SQL denegó una reserva válida. Se alinearon valores y se conservó la regresión | No implica que todos los errores se detecten con SQL |
| Datos sintéticos incompatibles con restricciones reales | RH-IAM-03: estado Inactivo en lugar de Deshabilitado | Falló CHECK SQL; se corrigió fixture, sin editar migración aplicada | Fallo de preparación, no prueba de denegación del servicio |
| Firmas y comportamiento intercontexto supuestos | RH-IAM-04: donante en lugar de donante_id; expediente esperado para evento no auditado | TypeError y 404; contraste con firma y catálogo | No se añadió un evento ficticio para hacer pasar la prueba |
| Caso administrativo sin organización omitido | RH-IAM-05, revisión de David en #16 | Reproducción SQL del UUID vacío; guard de perfil antes de consultar | Corrección revisada en #19, no auditoría exhaustiva de seguridad |
| Conflicto de interés incompleto | RH-IAM-06, revisión de David en #16 | Solicitante persistido y comprobado aunque no tenga membresía | No certifica la validez jurídica de evidencias |
| Verificación de transición sin cubrir pasos previos | RH-IAM-01: aceptar evidencia propia | Revisor obtenido de sesión y conflicto comprobado en evidencia | No se revalidaron automáticamente todos los datos históricos |
| Deriva de documentación entre incrementos | ADR-006 conservaba el bloqueo provisional después de implementar autorización | Comparación con fuentes y comentarios de Kelly; #23 actualizó ADR y contrato Actor | Documentación actualizada no equivale a NFR medido |

Fuentes: [registro de errores](../../../skills/revision-humana.md), [bitácora IAM](./prompt-logbook.md), [ADR-006](../../architecture/adr/ADR-006.md), [revisión #16](https://github.com/kellysolanomt/RescateAlimentosColombia/pull/16), [correcciones #19](https://github.com/kellysolanomt/RescateAlimentosColombia/pull/19) y [documentación #23](https://github.com/kellysolanomt/RescateAlimentosColombia/pull/23).

## Resultados alcanzados y siguiente etapa

El prototipo integra IAM, DON, RES y CUM con PostgreSQL. La validación combinó una suite de 447 pruebas y una regresión adicional del recorrido completo: publicación, reservas parciales, recogida, suspensión, bloqueo de nuevas operaciones, recepción de una entrega ya recogida y expediente auditable. Los defectos encontrados se corrigieron y quedaron como casos de regresión.

| Frente | Resultado de E2 | Trabajo siguiente |
|---|---|---|
| Autorización y suspensión | Reglas secuenciales integradas y verificadas con persistencia real | Evaluar la carrera entre suspensión y recogida concurrentes |
| Cobertura | Cinco escenarios fuente ejecutados con pytest-bdd, complementados con pruebas unitarias, HTTP y SQL | Ampliar la automatización BDD sobre los 47 escenarios declarados |
| Administración | Servicios, endpoints y controles de conflicto probados; recorrido integrado con organizaciones preparadas como fixtures | Encadenar el aprovisionamiento administrativo completo en la demostración HTTP |
| Rendimiento y recuperación | NFR definidos y pruebas funcionales de errores disponibles | Medir carga, latencia y recuperación de BD con el entorno de E1 |
| IA en operación | Auditoría y fallback integrados | Evaluar extracción real con Gemini y casos representativos de etiquetas |
| Evidencia de construcción | Prompts, bitácora, revisiones de PR y extractos literales disponibles | Completar la exportación nativa IAM y consolidar los índices del equipo |

La contribución principal de este trabajo es la identificación y corrección trazable de fallos concretos de IA en un prototipo integrado. Las entradas RH distinguen detección automática y revisión cruzada; RH-IAM-05/06 remiten a los hallazgos de David y las aprobaciones posteriores constan en los PR. [El índice IAM](../../ai-sessions/iam/README.md) reúne las evidencias disponibles. La evaluación se centra en estos casos observados; una comparación cuantitativa de productividad o modelos queda como otra línea de estudio.
