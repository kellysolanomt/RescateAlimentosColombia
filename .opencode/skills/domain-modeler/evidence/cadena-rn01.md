# Cadena RN-01 — Revalidación del cambio común

Fecha: 2026-11-30 · Responsable: Yeiner.

## Entrada común y bases

Entrada aplicada a las cuatro definiciones: «Revisar incrementalmente los criterios de receptoras ESAL, objeto social y logística certificada de RN-01; conservar IDs, identificar huecos y verificar la cobertura y su RTM».

Base histórica: 41aa593, con 30 escenarios IAM. Candidata histórica: 0773b6a, con 32. Son commits reales, exportados íntegros con git archive a dos carpetas temporales, sin alterar historial ni eliminar criterios para fabricar el caso.

Esta ejecución es una revalidación documental del cambio ya realizado, no una nueva generación de aquellas salidas ni una prueba independiente. El mismo asistente leyó y aplicó las instrucciones de domain-modeler (rama IAM), spec-writer (DON 9c701bc), bdd-validator (RES d7d64d3) y rtm-auditor (CUM f34b619).

## 1. domain-modeler — impacto

Esperado: detectar que Organización/EvidenciaVerificacion/I-IAM-04 ya incorporan los tres criterios. No agregar otro agregado ni RF. Identificar la cobertura negativa individual faltante.

Observado: RF-IAM-04 y ESC-IAM-16/17 ya cubren el positivo y la ausencia de logística; faltan negativos independientes para ESAL y objeto social. Delta de modelo: ninguno; delta de cobertura: ESC-IAM-31/32. No extender ESAL al donante.

## 2. spec-writer — contraste del delta existente

Entrada: informe de impacto anterior y artefactos antes/después.
Esperado: conservar RF-IAM-04 y los primeros 30 ESC; agregar ESC-IAM-31/32 y enlazarlos en requisitos y fila RF-IAM-04 de RTM.

Observado en la candidata: esos dos nuevos negativos existen, ambos para Receptora Pendiente con los otros criterios revisados, y ambos mantienen estado Pendiente sin OrganizacionVerificada. Se conserva prioridad MVP y no aparecen RF nuevos por la regla.

Casos inalcanzables: no se propuso aprobar si falta un criterio; los negativos verifican que el intento no produzca transición. Otros contextos se revisan por contrato, sin modificar sus carpetas.

## 3. bdd-validator — comparación semántica y parser

Parser gherkin-official aplicado a base y candidata. Comparación programática: los 30 IDs base siguen presentes; los únicos nuevos son ESC-IAM-31/32. Los casos de logística y aprobación no se retiraron. No se renumeraron escenarios.

RN-01 conserva casos negativos en IAM; el rechazo de reserva sin verificación con inventario intacto pertenece a ESC-RES-02, revisado en la rama RES. No se atribuye ese comportamiento de inventario a IAM.

Se comprobó sintaxis, identidad y comportamiento especificado; no se ejecutaron pasos BDD de una aplicación.

## 4. rtm-auditor — resultado determinista

Script exacto de CUM ejecutado con --root para cada exportación, sin --write.

| Base | Requisitos | Escenarios | Filas | Errores | Avisos |
|---|---|---|---|---|---|
| 41aa593 | 7 | 30 | 7 | 0 | 20 |
| 0773b6a | 7 | 32 | 7 | 0 | 20 |

Los avisos corresponden a ramas históricas con tres contextos sin especificar, reglas ajenas a IAM sin cobertura en esa rama y RTM global pendiente. El auditor ya daba cero errores antes: la ausencia de los dos negativos era un defecto semántico de cobertura, no un error de IDs.

## Entrega y límites

El caso común queda recorrido por las cuatro definiciones con entradas, esperado y observado conservados en esta evidencia. No se editaron las Skills de los compañeros ni sus evidencias. La consolidación global y revisión independiente del equipo siguen siendo tareas distintas de esta revalidación.
