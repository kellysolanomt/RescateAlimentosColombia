# Caso 1 — Criterios ESAL y logística certificada

Fecha: 2026-11-30 · Responsable: Yeiner · Aplicación por el mismo asistente Codex, no evaluación independiente.

## Entrada literal aplicada

Usa domain-modeler en modo análisis sobre el cambio común del equipo: las organizaciones receptoras deben ser ESAL con logística certificada, según la precisión de RN-01 ya adoptada en los planes. Compara con la base IAM 41aa593 y los contratos remotos disponibles. Identifica el delta necesario y los IDs existentes. No dupliques reglas ni apliques ESAL al donante.

## Base inspeccionada

- IAM: commit 41aa5933411910e522b3885a2d5e3d0c91cc4f73, dominio, requisitos, escenarios y RTM.
- RES: origin/feature/reservations-logistics en 49c32082812acaef786f2a121e8c2664460cf39d; dominio, requisito RF-RES-01 y escenarios ESC-RES-01/02.
- CUM: origin/feature/compliance-traceability en dc49e96b2ad461fc3615f2051209b58733d8eda5; dominio, requisitos y RTM de auditoría.
- Fuente de la regla: [propuesta del equipo](../../../../docs/plan/propuesta.md). Se analiza una regla de producto adoptada; no se realizó nueva verificación jurídica externa.

## Esperado antes de la aplicación

Conservar criterios por perfil, identificar cobertura real y no generar un RF duplicado. Remitir a propietarios cualquier cambio RES/CUM. Reconocer que la precisión de RN-01 ya está en el dominio.

## Salida observada

Clasificación: modelo ya incorporado; cobertura negativa específica incompleta. Delta de agregados/entidades/VO: ninguno. Organización y EvidenciaVerificacion ya representan el cambio mediante I-IAM-04. No hay necesidad de otro estado ni de una entidad ESAL separada.

| Contexto | Elemento | RF existente | ESC existente | Fila RTM | Acción propuesta |
|---|---|---|---|---|---|
| IAM | Organización / I-IAM-04 / evidencia de ESAL, objeto social y logística | RF-IAM-04 | ESC-IAM-16 y 17 | RF-IAM-04 | Conservar aprobación completa y negativo de logística; agregar negativos independientes para ESAL y objeto social |
| IAM | Habilitación de receptora | RF-IAM-03 | ESC-IAM-13 y 14 | RF-IAM-03 | Mantener; IAM decide verificación, RES no repite revisión documental |
| RES | Consulta de verificación vigente | RF-RES-01 | ESC-RES-01 y 02 | Por localizar: RTM RES no inspeccionada en esta aplicación | Proponer a Jose revisión de contrato, sin editar su contexto ni inventar IDs |
| CUM | Consumo de OrganizacionVerificada / OrganizacionSuspendida para auditoría | RF-CUM-01 | ESC-CUM-01 y 02, referenciados en RTM; contenido BDD no inspeccionado en este caso | RF-CUM-01 | Proponer a David acordar carga de eventos; no afirmar cobertura semántica del consumidor |

Inventario IAM al aplicar: ESC-IAM-01 a 30. Siguientes IDs libres propuestos: ESC-IAM-31 y ESC-IAM-32, ambos RF-IAM-04 / RN-01. No cambia prioridad MVP ni se asignan IDs nuevos de RF.

## Aplicación del delta autorizada en el contexto propio

Se agregan los dos negativos en [scenarios.feature](../../../../docs/specs/identity-access/scenarios.feature); se enlazan en [requirements.md](../../../../docs/specs/identity-access/requirements.md) y [traceability.csv](../../../../docs/specs/identity-access/traceability.csv). El dominio conserva I-IAM-04 y añade la referencia del cambio de cobertura. No se altera la base histórica para simular que faltaba el criterio.

## Esperado frente a observado y límites

Se conservan todos los RF/NFR y los primeros 30 ESC. La salida añade cobertura de dos condiciones distintas, no duplica el escenario de logística. No se detectó una alucinación de regla en esta aplicación. Persisten documentos aceptados, autoridad, vigencia y políticas del donante pendientes.

La entrega a spec-writer es el delta anterior. No se ejecutaron aquí spec-writer, bdd-validator ni rtm-auditor como cadena completa; esas validaciones siguen pendientes. Tampoco son pruebas de aplicación ejecutadas.
