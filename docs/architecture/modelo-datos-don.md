# Modelo de datos propuesto para Donaciones e inventario (DON)

El [diagrama entidad-relación](modelo-datos-don.mmd) describe el esquema lógico propuesto `don`. El
detalle de cada campo y sus reglas está en `specs/002-donations-inventory/data-model.md`, y las
decisiones, en su `research.md` (R2, R4 y R5). Los nombres y tipos definitivos los fija la migración
`001_don.sql`. Las referencias a organizaciones (IAM) y reservas (RES) son identificadores de texto,
sin llaves foráneas entre esquemas (ADR-002). Las llaves foráneas del diagrama son internas de `don`.

| Entidad | Restricciones y uso |
|---|---|
| Donación | Punto de recogida en un municipio del piloto (Funza, Mosquera o Madrid) y al menos un lote, cuyos identificadores guarda en `lotes` en el orden enviado (el reintento los devuelve igual). `publicada_en` queda nula si todos sus lotes quedaron en `Borrador`. |
| Lote | Raíz transaccional: cada compromiso bloquea su fila (`SELECT … FOR UPDATE`). Guarda los contadores `comprometida`, `consumida`, `no_aprovechada` y `faltante`; `disponible` es una columna generada con su fórmula (I-LOT-5) y un `CHECK (disponible >= 0)`, así que ningún cambio puede dejar negativo el disponible de un lote publicado. El `CHECK` no se exige a los `Borrador`, porque un borrador guarda la cantidad inválida que se envió junto con su motivo; a cambio, otro `CHECK` impide que un `Borrador` tenga movimientos. `limite_utc` es el fin del día de la fecha límite en hora de Colombia: con él y el plazo de aprovechamiento, la vigencia se calcula por la hora en cada operación, sin confiar en el estado guardado. El municipio se copia de la donación para filtrar el catálogo con un índice parcial sobre los lotes `Publicado`, ordenado por `limite_utc`. |
| Asignación | Compromiso de unidades para una reserva de RES. La clave de idempotencia es única por reserva, `UNIQUE (reserva_id, clave_idempotencia)`: para la misma reserva, con el mismo lote y la misma cantidad devuelve la asignación original, y con otro lote u otra cantidad se rechaza; la misma clave con otra reserva es otra asignación (I-LOT-7). Una vez `Liberada` o `Consumida` no vuelve a moverse; al consumir guarda lo entregado y lo faltante, que no vuelve al disponible (I-LOT-9). |
| Aviso | Bandeja de la plataforma para las alertas de vencimiento y los recordatorios finales (RN-10). Como máximo uno por lote y tipo, con restricción única; el donante ve los de su organización y el administrador, todos. |
| Solicitud de publicación | Idempotencia de la publicación: clave única por organización con la huella del cuerpo, para que un reintento tras una falla no duplique la donación. |

El compromiso, la liberación y el consumo escriben en la transacción de RES, junto con sus eventos en
la bandeja de salida (`shared.outbox`). Si RES falla después, se revierte todo. La publicación, sus
avisos y sus eventos van en una sola transacción de DON. La revisión horaria procesa cada lote en su
propia transacción, con `FOR UPDATE SKIP LOCKED` y una actualización condicional de `alertado` y
`recordado`, para que una ejecución repetida, solapada o fallida no duplique avisos.

**Trazabilidad.** RF-DON-01 a RF-DON-06, RF-DON-10 y RF-DON-11; NFR-DON-01 y NFR-DON-02; ADR-002,
ADR-003 y ADR-005. Es un diseño: la migración, las pruebas de concurrencia con PostgreSQL y la
revisión horaria se validan en la implementación (`specs/002-donations-inventory/quickstart.md`).
