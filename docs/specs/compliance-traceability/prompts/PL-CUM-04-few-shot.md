# PL-CUM-04 — Transcripción literal (Few-Shot)

Herramienta: Claude Code, con un subagente sin contexto previo como modelo consultado (Claude Opus 5.5). Fecha: 2026-11-29. Resumen y análisis en `../prompt-logbook.md`.

## Iteración 1 — Prompt inicial

````text
Eres analista de requisitos de una plataforma colombiana de donación de excedentes de alimentos. Escribe escenarios Gherkin en español siguiendo el estilo de estos ejemplos.

Ejemplo 1:
```gherkin
  @RF-CUM-03 @RN-11 @RN-12 @ESC-CUM-05
  Escenario: Se emite el soporte al confirmar la recepción completa
    Dado que la entrega "E-300" del lote "L-100" tiene 30 unidades reservadas y 30 entregadas
    Cuando CUM recibe "RecepcionConfirmada" de la entrega "E-300" con 30 unidades recibidas, costo de transporte declarado de 0 COP y aviso de responsabilidad aceptado
    Entonces se emite 1 soporte de donación en estado "Emitido" para la entrega "E-300"
    Y el soporte contiene donante, receptora, lote "L-100", 30 unidades reservadas, 30 entregadas y 30 recibidas
    Y el soporte muestra el costo de transporte de 0 COP en un campo propio
    Y el soporte incluye el aviso de que la plataforma no certifica calidad ni inocuidad
```

Ejemplo 2:
```gherkin
  @RF-CUM-03 @RN-07 @RN-06 @ESC-CUM-07
  Escenario: Una confirmación repetida no genera un segundo soporte
    Dado que la entrega "E-300" ya tiene el soporte "SOP-2026-000001" emitido
    Cuando CUM recibe otra vez "RecepcionConfirmada" de la entrega "E-300"
    Entonces la entrega "E-300" sigue teniendo 1 solo soporte, "SOP-2026-000001"
    Y no se emite el evento "SoporteDonacionEmitido"
```

Tarea: escribe escenarios para RF-CUM-03 cuando el evento "RecepcionConfirmada" llega con datos inválidos.
````

## Iteración 1 — Respuesta (extracto literal)

```gherkin
  @RF-CUM-03 @ESC-CUM-08
  Escenario: Se rechaza una confirmación con más unidades recibidas que entregadas
    Dado que la entrega "E-301" del lote "L-101" tiene 30 unidades reservadas y 30 entregadas
    Cuando CUM recibe "RecepcionConfirmada" de la entrega "E-301" con 35 unidades recibidas, costo de transporte declarado de 0 COP y aviso de responsabilidad aceptado
    Entonces CUM rechaza el evento con el motivo "Unidades recibidas superan las entregadas"
    Y la entrega "E-301" no tiene ningún soporte de donación
    Y no se emite el evento "SoporteDonacionEmitido"

  @RF-CUM-03 @ESC-CUM-09
  Escenario: Se rechaza una confirmación con unidades recibidas en cero o negativas
    ...
    Cuando CUM recibe "RecepcionConfirmada" de la entrega "E-302" con -5 unidades recibidas, ...
    Entonces CUM rechaza el evento con el motivo "Unidades recibidas deben ser mayores que cero"
```

Además: costo negativo (ESC-CUM-10), costo no declarado (11), aviso no aceptado (12), entrega inexistente (13) y "un evento rechazado no impide emitir el soporte con una confirmación válida posterior" (14). El modelo declaró sus supuestos: no puso etiquetas RN "porque no conozco el contenido de las RN", asumió que "CUM rechaza el evento con un motivo" y dejó fuera la recepción parcial "porque dependen de reglas que no conozco".

## Iteración 1 — Defectos

1. **IDs que colisionan:** ESC-CUM-08 a 14 ya existían. El prompt no indicaba el siguiente ID libre.
2. **Sin etiquetas `@RN-NN`:** el prompt no incluía las reglas.
3. **Error semántico:** trata un evento de dominio (un hecho ya ocurrido en RES) como un comando que CUM puede rechazar.
4. **Ambigüedad:** trata 0 unidades recibidas como inválido, cuando puede ser una pérdida total explicada por una novedad.
5. **Caso omitido:** recibidas < entregadas sin novedad (I-SOP-3).

## Iteración 2 — Prompt refinado

````text
Eres analista de requisitos de una plataforma colombiana de donación de excedentes de alimentos. Escribe escenarios Gherkin en español siguiendo el estilo de los ejemplos.

Contexto obligatorio:
- `RecepcionConfirmada` es un **evento de dominio** que publica el contexto RES cuando la receptora confirma la recepción. Es un hecho ya ocurrido: CUM (el consumidor) **no puede rechazarlo**. RES ya valida los datos al recibir el comando; CUM hace una validación defensiva.
- Si los datos del evento violan un invariante de CUM, CUM: (1) no emite soporte, (2) registra el evento en auditoría con la marca "anomalía" y el invariante violado, y (3) deja la entrega en la bandeja de revisión del administrador. Nunca descarta el evento en silencio.
- Invariantes del soporte:
  - I-SOP-1: solo se emite para una entrega cerrada (RN-06: no se confirma una recepción sin una recolección previa registrada).
  - I-SOP-2: máximo un soporte "Emitido" por entrega (RN-07).
  - I-SOP-3: recibida ≤ entregada ≤ reservada; si recibida < entregada, debe haber al menos una novedad.
  - I-SOP-5: el soporte incluye el aviso de responsabilidad aceptado (RN-12: la plataforma no certifica calidad; la responsabilidad del recibo es de la receptora).
- RN-11: el soporte lleva el costo de transporte declarado por la receptora, desagregado y ≥ 0 (0 es válido).
- Recibidas = 0 con una novedad que explica la diferencia (p. ej., "Daño" por todas las unidades) **no es anomalía**: es una pérdida total. No se emite soporte, porque no hubo donación recibida, pero se audita normalmente.

Etiquetas: cada escenario lleva `@RF-CUM-03`, las `@RN-NN` que ejercita y un ID único empezando en `@ESC-CUM-25`. Un comportamiento por escenario, datos concretos.

[Ejemplo 1 y Ejemplo 2: idénticos a la iteración 1]

Tarea: escribe los escenarios para RF-CUM-03 cuando `RecepcionConfirmada` llega con datos que violan los invariantes, más el caso de pérdida total. Cubre cada invariante violable una sola vez. Al final, lista en una línea cada supuesto que hayas tenido que hacer.
````

## Iteración 2 — Respuesta (resumen; los escenarios integrados están en `../scenarios.feature`)

Seis escenarios, cada uno con "no se emite soporte + auditoría con marca anomalía + bandeja de revisión":
- I-SOP-1: recepción sin recolección previa.
- I-SOP-2: segunda confirmación **con datos distintos**; caso nuevo, distinto del duplicado idéntico de ESC-CUM-07.
- I-SOP-3: esquema con tres variantes (35 > 30 recibidas, 40 entregadas > 30 reservadas, 26 < 30 sin novedad).
- Costo negativo.
- Aviso no aceptado.
- Pérdida total, sin marca de anomalía.

Supuesto declarado por el modelo, literal: "El costo negativo (RN-11) lo traté como un invariante violable más. Probablemente es el I-SOP-4 que falta en la lista".

## Iteración 2 — Defectos y verificación

- **Defecto del prompt, no del modelo:** la lista saltaba I-SOP-4 (inmutabilidad), y eso evidenció que "costo ≥ 0" no era un invariante explícito del dominio. Se agregó I-SOP-6 en `../domain.md`.
- **Ambigüedad de la especificación:** RN-11 dice "cada entrega cerrada genera un soporte", pero en una pérdida total no hay donación recibida que certificar. Se documentó la excepción en RF-CUM-03 como `[PENDIENTE]` de validación con el equipo.
- **Verificación:** escenarios revisados contra los invariantes de `../domain.md` §3.2 y ejecución de `rtm-auditor` (0 errores).
