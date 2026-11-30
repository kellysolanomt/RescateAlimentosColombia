# Correcciones de la Skill `spec-writer`

Alucinaciones, regresiones y ambigüedades detectadas al validar la Skill, y cómo se corrigió su definición (`../SKILL.md`). Bitácora: PL-DON-06.

| # | Detectado en | Problema | Tipo | Corrección en `SKILL.md` |
|---|---|---|---|---|
| C-1 | Caso 1, Skill v1 | Escribió ESC-DON-42 y ESC-DON-43 para consumir en lotes `Cerrado` y `Vencido`, que no pueden ocurrir porque RES solo registra recogidas con la reserva vigente. `audit_rtm.py` dio 0 errores igual | Alucinación por analogía y sobreespecificación | Nuevo paso 4: comprobar la alcanzabilidad contra `domain.md` antes de escribir un escenario y reportar los «casos inalcanzables». `domain.md` se agrega como entrada de solo lectura |
| C-2 | Caso 1, Skill v1 | El script valida IDs y etiquetas, no el sentido de un escenario, y la v1 trataba su 0 errores como prueba suficiente | Exceso de confianza en la verificación automática | El paso 6 ahora exige releer cada escenario nuevo contra el paso 4 después del script: «0 errores del script no garantiza que el escenario tenga sentido» |
| C-3 | Caso 1, Skill v1 | Se consideró etiquetar RN-04 por su parecido con la liberación de reservas expiradas, y se descartó. La decisión dependió del criterio del modelo, no de una regla de la Skill | Riesgo de alucinación (evitada) | Nueva restricción: no agregar una regla «por analogía», solo si su texto cubre el comportamiento y un escenario la ejercita |
| C-4 | Caso 1, Skill v1 | La v1 no leía `domain.md`, así que no podía ver que la fórmula de I-LOT-5 ya devuelve al disponible la cantidad no entregada, ni que hace falta una regla explícita en I-LOT-9 | Ambigüedad no detectable con las entradas de la v1 | El paso 4 incluye revisar si el cambio contradice una invariante o si una fórmula ya lo implica, y reportarlo al dueño del dominio sin editarlo |
| C-6 | Caso 3 (detectado por Jose en la revisión del PR) | En PL-DON-06 el modelo escribió «al consumir, el lote siempre está elegible», pero por definición un lote `Agotado` no es elegible. Ni la Skill ni `audit_rtm.py` lo detectaron | Incoherencia con el lenguaje ubicuo | El paso 4 ahora exige comprobar que cada término del lenguaje ubicuo usado cumpla su definición en `domain.md` para ese estado. Se separaron «lote elegible» y «lote vigente» |
| C-5 | Caso 1, Skill v1 | «Siguiente número libre» podía leerse como «reutilizar IDs descartados en una copia». ESC-DON-42 y 43 se descartaron sin llegar a publicarse | Ambigüedad | El paso 5 aclara que es un número que nunca se haya usado en la especificación vigente |

Restricciones que la v1 ya traía, aprendidas en PL-DON-01 a 05 antes de crear la Skill:

- No mencionar un `RN-NN` en la línea `**Reglas:**` si no aplica (PL-DON-05, hallazgo T: `audit_rtm.py` lo leyó como regla declarada).
- No etiquetar reglas que no estén en `propuesta.md` §7 (PL-DON-04, hallazgos N y O).
- No escribir escenarios para comportamiento pendiente (PL-DON-04, hallazgo S).
- No editar carpetas de otros contextos (`AGENTS.md` §2).
