# Especificación de Reservas y logística

**Entrega 2 · Especificación posterior a la implementación de RES.** Alcance de referencia: [requisitos E1](../../docs/specs/reservations-logistics/requirements.md), [reglas y dominio](../../docs/specs/reservations-logistics/domain.md), [escenarios E1](../../docs/specs/reservations-logistics/scenarios.feature) y [matriz RES](../../docs/specs/reservations-logistics/traceability.csv).

| Prioridad | Historia y resultado esperado | Trazabilidad E1 |
|---|---|---|
| P1 | Como receptora verificada, reservo una parte de un lote. Al competir por el saldo, solo se comprometen unidades disponibles. Un reintento autorizado devuelve el resultado previo y una carga distinta con la misma clave produce conflicto. | RF-RES-01 y RF-RES-02 · ESC-RES-01 a 05 · RN-01, RN-02, RN-05, RN-07, RN-08 |
| P1 | Como receptora titular, cancelo mi reserva activa. El sistema también puede expirar reservas activas y delega a DON el destino de las unidades liberadas. | RF-RES-03 · ESC-RES-06 a 08 · RN-04, RN-05, RN-08 |
| P1 | Como donante titular, registro la recogida directa con el código y la cantidad efectivamente entregada. Si entrego menos, DON registra la diferencia como faltante. | RF-RES-04 · ESC-RES-09 a 11 · RN-05, RN-07, RN-08 |
| P1 | Como receptora titular, confirmo la recepción después de la recogida, acepto la versión del aviso y registro el costo y una novedad si difiere la cantidad. | RF-RES-05 · ESC-RES-12 a 14 y 18 · RN-06, RN-07, RN-08, RN-11, RN-12 |

El código se entrega en la respuesta inicial. Si se pierde, el reintento devuelve la reserva sin código. Si sigue activa, la receptora puede cancelar y reservar otra vez sujeto al saldo. El vencimiento se calcula desde el instante más tardío entre creación e inicio de la ventana, suma 30 minutos por defecto y se limita por el fin de la ventana y el plazo de aprovechamiento.

La recogida exige una reserva activa dentro de la ventana y condiciones confirmadas. La recepción puede declarar desde cero hasta la cantidad recogida. Las transiciones, eventos y respuestas se comprueban según el [plan](plan.md). La asignación de transportadores queda fuera del MVP.

**Criterios de éxito.** Los escenarios funcionales se contrastan con las pruebas existentes de RES y los puertos que estas usan. NFR-RES-01 (ESC-RES-15) y NFR-RES-02 (ESC-RES-16 y 17) conservan las metas de rendimiento y recuperación de E1 como objetivos por medir. Se requiere una ejecución separada del flujo completo con IAM y DON reales y consulta de auditoría en CUM.
