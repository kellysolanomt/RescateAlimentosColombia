# PL-CUM-05 — Transcripción literal (prompt directo vs. Chain-of-Thought)

Herramienta: Claude Code, con un subagente sin contexto previo como modelo consultado (Claude Opus 5.5); cada prompt se envió a un subagente nuevo. Fecha: 2026-11-29. Resumen y análisis en `../prompt-logbook.md`.

## Iteración 1 — Prompt directo (línea base)

```text
Contexto: en una plataforma de donación de alimentos, el módulo CUM emite un "soporte de donación" cuando recibe el evento "RecepcionConfirmada" de una entrega. Regla: como máximo un soporte "Emitido" por entrega; un evento repetido no debe duplicar nada. Los eventos llegan por una cola con entrega "al menos una vez" y hay 2 instancias del consumidor.

Escribe en Gherkin (español) el escenario que verifica que no se duplican soportes cuando llegan dos "RecepcionConfirmada" de la misma entrega al mismo tiempo.
```

## Iteración 1 — Respuesta (extracto literal)

```gherkin
  Escenario: Dos "RecepcionConfirmada" de la misma entrega procesadas al mismo tiempo
    Dado que la cola tiene dos eventos "RecepcionConfirmada" para la entrega "ENT-1001"
    Y que cada instancia del consumidor recibe uno de los dos eventos
    Cuando ambas instancias procesan su evento de forma simultánea
    Entonces existe exactamente 1 soporte de donación en estado "Emitido" para la entrega "ENT-1001"
    Y se publica un solo evento "SoporteEmitido" para la entrega "ENT-1001"
    Y el evento que no emitió el soporte queda registrado como duplicado y no genera error
    Y ambos mensajes se confirman (ack) en la cola y ninguno queda pendiente de reintento
```

En notas, la respuesta sugirió forzar la simultaneidad con una barrera, probar con el mismo `eventId` y con `eventId` distintos, y usar una restricción única en base de datos.

## Iteración 1 — Defectos

1. Un solo escenario, sin recorrer las secuencias posibles.
2. **Omite** la caída del consumidor entre guardar y confirmar, la unicidad del consecutivo `SOP-AAAA-NNNNNN` entre entregas distintas y la confirmación que llega después de una anulación.
3. Sin etiquetas (`@RF-…`, `@RN-…`, `@ESC-…`).
4. Inventa el nombre del evento ("SoporteEmitido", cuando el lenguaje ubicuo dice `SoporteDonacionEmitido`) y el formato de ID ("ENT-1001").

## Iteración 2 — Prompt refinado con Chain-of-Thought

```text
Eres analista de requisitos y especialista en sistemas distribuidos. Contexto del módulo CUM de una plataforma colombiana de donación de alimentos:

- Al consumir el evento de dominio `RecepcionConfirmada` (de una entrega), CUM emite un `SoporteDonacion` con número consecutivo `SOP-AAAA-NNNNNN` y publica `SoporteDonacionEmitido`.
- Invariante I-SOP-2: como máximo un soporte en estado `Emitido` por entrega (regla RN-07: un evento repetido no duplica nada). Un soporte puede pasar a `Anulado` y luego emitirse otro para la misma entrega (requisito RF-CUM-07, prioridad Posterior).
- La cola entrega "al menos una vez"; hay 2 instancias del consumidor. Los eventos tienen un `idEvento`.
- Convenciones: Gherkin en español (`Dado`, `Cuando`, `Entonces`, `Y`); identificadores de entrega como "E-300"; cada escenario lleva las etiquetas `@RF-CUM-03 @RN-07` y un ID `@ESC-CUM-NN` empezando en 19; datos concretos; un comportamiento por escenario.

Razona paso a paso antes de escribir:
1. Enumera las secuencias (interleavings) posibles entre las 2 instancias que puedan romper I-SOP-2 o la unicidad del consecutivo. Considera como mínimo: reentrega del mismo `idEvento`, dos eventos distintos para la misma entrega, caída del consumidor después de guardar el soporte y antes de confirmar (ack) el mensaje, dos entregas distintas que se cierran a la vez, y una confirmación que llega después de que el soporte se anuló.
2. Para cada secuencia, indica el estado final correcto y qué mecanismo lo garantiza.
3. Agrupa las secuencias que producen el mismo comportamiento observable y descarta las que ya cubriría otra.

Después escribe solo los escenarios Gherkin necesarios, cada uno con un `Entonces` verificable. No inventes nombres de eventos distintos de los dados.
```

## Iteración 2 — Respuesta (resumen; escenarios integrados como ESC-CUM-25 a 29 en `../scenarios.feature`)

- **Paso 1:** 9 secuencias (S1, S2, S3, S4a, S4b, S4c, S5, S6a/b, S7), cada una con la falla que causaría una implementación ingenua de "consultar y luego insertar".
- **Paso 2:** mecanismo de una transacción con bandeja de entrada `UNIQUE(idEvento)`, marca de emisión `UNIQUE(idEntrega)`, índice único parcial de `Emitido`, contador anual con `SELECT … FOR UPDATE` y *outbox*.
- **Paso 3:** agrupó S1 con S2 y S6a con S6b. Separó S3 de S1 porque "una implementación que solo deduplique por `idEvento` pasaría ESC-CUM-19 y fallaría aquí". Descartó S4b por no ser observable (es un requisito de diseño) y S7 por pertenecer a RF-CUM-07.
- Señaló como decisiones abiertas si el consecutivo admite huecos, de qué fecha sale el año `AAAA` y la suposición de que una confirmación tras una anulación nunca reemite.
- Advirtió que su `Entonces` sobre el consecutivo en ESC-CUM-23 era frágil y propuso cambiarlo por "no se asigna ningún consecutivo nuevo".

## Iteración 2 — Defectos y verificación

- **Conflicto con PL-CUM-04:** su ESC-CUM-20 trataba un segundo evento de la misma entrega como duplicado silencioso, mientras que PL-CUM-04 lo trataba como anomalía. Se resolvió distinguiendo **datos idénticos** (duplicado, ESC-CUM-26) de **datos distintos** (anomalía, ESC-CUM-20), y se agregó la regla en `../domain.md` §3.2.
- La `Característica` y los `Antecedentes` propios no caben en el archivo, que tiene una sola `Característica`; los antecedentes se pasaron a pasos `Dado` de cada escenario.
- Se aplicó la corrección que la misma respuesta sugirió para ESC-CUM-29 (antes 23).
- **Verificación:** contraste con los invariantes I-SOP-2, 7 y 8, y ejecución de `rtm-auditor` (0 errores).
