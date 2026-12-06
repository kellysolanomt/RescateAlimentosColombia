---
name: contract-checker
description: Contrasta las operaciones HTTP y los eventos implementados con los contratos publicados y los requisitos de la Entrega 1.
---

# Verificación de contratos para la Entrega 2

## Entradas

- Contrato OpenAPI versionado, OpenAPI exportado por la aplicación en ejecución y revisión Git de ambos.
- Catálogo de eventos acordado y mensajes capturados en pruebas a través del publicador o de la bandeja de salida.
- Requisitos y escenarios de aceptación del contexto. En RES, usar RF-RES-01 a RF-RES-05.

## Procedimiento

1. Identificar la revisión de cada entrada y el alcance del contexto. Registrar como pendiente cualquier contrato provisional o artefacto no disponible.
2. Comparar pares método y ruta, parámetros (incluida su obligatoriedad), autenticación, códigos de respuesta y esquemas de entrada y salida. Resolver referencias internas antes de comparar. Informar rutas y campos faltantes e inesperados. Una diferencia entre versiones de OpenAPI requiere comprobar su significado antes de reportarla como un incumplimiento.
3. Contrastar nombres y versiones de eventos, campos obligatorios, tipos, unidades e identificador de evento. Utilizar mensajes observados en la ejecución y conservar ejemplos sin datos sensibles. Un evento de recogida nunca incluye el código de recogida.
4. Corroborar el comportamiento con escenarios de aceptación. Para RES, comprobar que los reintentos con la misma clave no duplican reservas ni eventos, que el faltante queda en inventario y que una recepción sin aviso aceptado se rechaza. La coincidencia de esquemas por sí sola no demuestra atomicidad.
5. Reportar cada diferencia con requisito o escenario, contrato esperado, resultado observado, evidencia y propuesta de corrección. Repetir la verificación tras el ajuste. Registrar errores reales de generación y su corrección en la revisión humana.

## Resultado

Informar por separado los hallazgos confirmados y las comprobaciones pendientes por falta de entradas. Ejemplos de revisión: ruta implementada sin contrato, evento que omite el costo declarado, reserva repetida que emite dos identificadores. Etiquetar cualquier defecto sembrado como control, con evidencia de su detección.

## Comprobación automatizada inicial

Ejecutar `python skills/contract-checker/scripts/check_openapi.py CONTRATO.json EXPORTADO.json --prefix /reservas`. El script compara operaciones, campos obligatorios y límites enum/const de primer nivel del cuerpo JSON. Devuelve 0 si coinciden, 1 si encuentra diferencias y 2 si la comparación no pudo ejecutarse. Para autenticación, respuestas, tipos, campos anidados y eventos, aplicar el procedimiento anterior. Ver evidence/control-openapi.md para el caso reproducible.
