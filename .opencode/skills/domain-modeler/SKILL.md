---
name: domain-modeler
description: Analiza el impacto incremental de un cambio de alcance o regla en el modelo DDD y su trazabilidad de RescateAlimentos Colombia; produce un delta verificable para spec-writer conservando IDs.
---

# Analizar un cambio de dominio

Recibe la descripción del cambio, su estado (acordado o propuesto), la base de comparación y los contextos afectados. Lee [AGENTS.md](../../../AGENTS.md), la regla vigente en [propuesta.md](../../../docs/plan/propuesta.md) y los artefactos pertinentes. La cadena y el caso común están en [la guía del equipo](../README.md).

## Trabajo sobre evidencia

- Registra revisión/rama o hash de la base; compara con la versión vigente. Lee dominio, requisitos, escenarios y RTM antes de declarar impacto. Para otro contexto disponible solo en una rama, identifica esa rama; una referencia a una propuesta no es un acuerdo de integración.
- Clasifica el cambio: nuevo, parcialmente incorporado, ya incorporado, contradictorio o insuficientemente definido. Si ya está incorporado, informa el delta vacío; no dupliques entidades, RF ni escenarios para simular evolución.
- Identifica términos del lenguaje ubicuo, raíces, entidades, objetos de valor, invariantes, transiciones y eventos afectados. Diferencia impacto directo de revisión de contrato. Conserva límites de propiedad: no cambies carpetas ajenas ni consolidados.
- Enlaza cada impacto a RF/NFR, ESC y filas de RTM que realmente existan. Si no leíste el artefacto o no hay ID, marca “por localizar”, sin inventarlo. No atribuyas cobertura ejecutada a escenarios escritos.
- Conserva IDs existentes. Si falta comportamiento, describe el hueco y propón el siguiente ID libre solo tras inspeccionar el archivo. Una regla legal citada por el usuario se trata como entrada hasta contrastarla con la investigación del equipo; si requiere nueva comprobación externa, indícalo sin certificarla.
- Si faltan criterios de decisión, lista la pregunta concreta y el comportamiento que no puede cerrarse. No conviertas una ambigüedad en un requisito aprobado.

## Salida para la siguiente Skill

Entrega un informe con:
1. Cambio, fuente, estado y base inspeccionada.
2. Clasificación y delta concreto del modelo (o justificación de que no hay delta).
3. Tabla: contexto, elemento/invariante, requisito existente, escenario existente, fila RTM y acción propuesta.
4. Contratos y propuestas a otros propietarios; decisiones pendientes.
5. Verificaciones realizadas y límites; entrega a spec-writer con los IDs que debe preservar.

En modo análisis no edites specs. Si se pidió aplicar el cambio dentro del contexto propio, actualiza conjuntamente dominio y los artefactos afectados, o lista exactamente qué queda pendiente; no reescribas secciones sin relación. La cadena posterior corresponde a spec-writer, bdd-validator y rtm-auditor: no declares sus resultados sin ejecutarlas.

## Validación

Contrasta cada ID y cita con los archivos leídos, y el antes/después con la base declarada. Verifica que el delta no extiende la regla a actores distintos. Para el caso común ESAL, comprobar receptoras sin exigir ESAL al donante; RN-01 sigue exigiendo verificación para publicar. Registra entrada literal, salida real, esperado frente a observado y correcciones en evidence. No inventes una falla ni alteres una base real para aparentar un cambio histórico.
