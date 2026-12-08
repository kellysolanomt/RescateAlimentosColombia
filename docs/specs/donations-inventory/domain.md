# Modelo de dominio — Donaciones e inventario (`DON`)

Responsable: **Kelly** · Revisor: **Jose** · Estado: borrador para revisión (29-nov-2026)

Generado con el prompt PL-DON-02 (`prompt-logbook.md`). Fuentes: `AGENTS.md` §3, `docs/plan/propuesta.md` §5 y §7, `docs/research/fechas-consumo.md` §3–4 y PL-DON-01.

## 1. Propósito y límites del contexto

DON responde a dos preguntas: **¿qué alimentos hay disponibles para donar, en qué cantidad y hasta cuándo?** (catálogo e inventario) y **¿este lote puede publicarse o comprometerse?** (elegibilidad).

| Dentro de DON | Fuera de DON (contexto dueño) |
|---|---|
| Publicar donaciones y lotes con categoría, cantidad, fecha límite y plazo de aprovechamiento | Decidir quién puede publicar o reservar: IAM verifica organizaciones (RN-01, P-DON-01) |
| Aplicar las invariantes de publicación: fecha límite vigente y categoría admitida (RN-03) | Prevalidar el lote con reglas e IA: CUM, que es consultiva y no bloquea (RN-09) |
| Llevar el saldo de cada lote y comprometer, liberar o consumir unidades de forma atómica (RN-02) | Gestionar reservas, recogidas y confirmaciones: RES |
| Alertar los lotes según RN-10 | Auditar las operaciones y emitir el soporte de donación: CUM (RN-08, RN-11) |
| Mantener el catálogo de categorías admitidas del piloto | Certificar calidad o inocuidad: nadie en la plataforma lo hace (RN-12) |

DON **no escribe** en los modelos de otros contextos. Expone puertos (§5) y emite eventos (§4).

## 2. Lenguaje ubicuo del contexto

Se suman a los términos base de `AGENTS.md` §3.

| Término | Significado |
|---|---|
| Fecha límite | Fecha a partir de la cual el lote ya no puede publicarse ni comprometerse. Tiene un tipo. |
| Tipo de fecha límite | `vencimiento`: «fecha límite de utilización» rotulada (Res. 5109 de 2005, art. 3). `duracionMinima`: «consumir preferentemente antes de» rotulada (ídem). `estimada`: fecha que declara el donante para productos exentos de rotular fecha (Res. 5109, num. 5.6.3 g) o frescos a granel. |
| Plazo de aprovechamiento | Último instante en que el lote puede recogerse en la plataforma. Nunca es posterior a la fecha límite. |
| Ventana de recogida | Franja horaria en que el donante entrega el lote (inicio incluido, fin excluido; igual que en RES). |
| Categoría admitida | Categoría del piloto en que puede publicarse un lote (CAT-01 a CAT-06). Ninguna requiere cadena de frío (propuesta §5). |
| Lote elegible | Lote `Publicado` cuya fecha límite y plazo de aprovechamiento siguen vigentes. Es lo que se exige para **comprometer** (crear reservas nuevas). Solo un lote elegible ofrece unidades en el catálogo. |
| Lote vigente | Lote `Publicado` o `Agotado` cuya fecha límite y plazo de aprovechamiento siguen vigentes. Es lo que se exige para **consumir** (recoger una reserva ya hecha) y para que una liberación devuelva unidades al disponible. Todo lote elegible es vigente, pero un lote `Agotado` es vigente sin ser elegible. |
| Lote cerrado | Lote cuyo **plazo de aprovechamiento** ya se cumplió, pero cuyo alimento sigue dentro de su fecha límite. No ofrece unidades, y el donante puede extender el plazo. |
| Lote vencido | Lote cuya **fecha límite** ya pasó. El alimento no puede donarse por la plataforma (RN-03). Es un estado final. |
| Extensión del plazo | Decisión del donante de aceptar recogidas después del plazo de aprovechamiento original, con un plazo nuevo que no supera la fecha límite. |
| Cantidad disponible | Unidades del lote que aún pueden comprometerse. |
| Cantidad faltante | Unidades comprometidas que el donante no entregó en una recogida parcial porque no las tenía. No vuelven al catálogo, y no cuentan como alimento perdido (no aprovechado). Es el mismo «faltante» que registra RES. |
| Asignación | Compromiso de una cantidad del lote para una reserva de RES. Puede estar comprometida, liberada o consumida. |
| Alerta de vencimiento | Aviso a los administradores y al donante sobre un lote según RN-10 (§3.1, I-LOT-10). |
| Declaración del donante | Lo que el donante afirma al publicar: aptitud para consumo humano, condiciones de conservación y, si aplica, fecha estimada. No es una certificación (RN-12). |
| Punto de recogida | Dirección y municipio donde se entrega la donación. Es la base del filtro por municipio del catálogo. |

## 3. Agregados

### 3.1 `Lote` (raíz)

Es el agregado transaccional: cada reserva compromete unidades de **un** lote, así que la concurrencia se controla aquí.

| Elemento | Tipo | Descripción |
|---|---|---|
| `id` | Identificador | Único, asignado por DON |
| `donacionId` | Identificador | Donación a la que pertenece (§3.2) |
| `alimento` | Texto | Descripción, p. ej. «pan blanco tajado» |
| `categoria` | VO `CategoriaRef` | Código `CAT-NN` de la categoría admitida |
| `cantidadTotal` | VO `Cantidad` | Valor > 0 y unidad |
| `pesoUnitarioKg` | Decimal | Peso por unidad en kg, > 0. Lo necesita CUM para `kgRescatados` |
| `fechaLimite` | VO `FechaLimite` | Fecha y tipo (`vencimiento` · `duracionMinima` · `estimada`) |
| `plazoAprovechamiento` | Fecha-hora UTC | ≤ fecha límite |
| `ventanaRecogida` | VO `VentanaRecogida` | Inicio y fin, en UTC |
| `conservacion` | VO `CondicionConservacion` | Texto declarado por el donante, p. ej. «lugar fresco y seco» |
| `declaracion` | VO `DeclaracionDonante` | Aptitud para consumo humano aceptada, por quién y cuándo |
| `asignaciones` | Lista de entidad `Asignacion` | Ver más abajo |
| `cantidadNoAprovechada` | VO `Cantidad` | Unidades que existían y salieron del catálogo sin entregarse: las que quedaban cuando el lote pasó a `Vencido` o `Retirado`, y las que se liberaron cuando el lote ya estaba `Cerrado`, `Vencido` o `Retirado` (I-LOT-8, I-LOT-14). Empieza en 0 y solo crece |
| `cantidadFaltante` | VO `Cantidad` | Unidades comprometidas que no se entregaron en una recogida parcial (I-LOT-9). Es un campo separado de `cantidadNoAprovechada` para que los indicadores de CUM no cuenten como desperdicio algo que nunca existió. Empieza en 0 y solo crece |
| `estado` | Enum | `Borrador` · `Publicado` · `Agotado` · `Cerrado` · `Vencido` · `Retirado` (§3.4) |
| `alertado` | Booleano | Si ya se emitió la alerta de RN-10 |
| `recordado` | Booleano | Si ya se envió el recordatorio final (§5.1) |

**Entidad `Asignacion`**

| Elemento | Tipo | Descripción |
|---|---|---|
| `id` | Identificador | Referencia estable que DON devuelve a RES |
| `reservaId` | Identificador | Reserva de RES que la originó |
| `claveIdempotencia` | Texto | La que envía RES; única por reserva (I-LOT-7) |
| `cantidad` | VO `Cantidad` | Comprometida, en la unidad del lote |
| `cantidadConsumida` | VO `Cantidad` | Lo que se entregó según la recogida |
| `estado` | Enum | `Comprometida` · `Liberada` · `Consumida` |

**Value Objects**

- `Cantidad`: valor decimal > 0 y unidad. Dos cantidades solo se suman o comparan si tienen la misma unidad. Unidades admitidas: `unidad`, `kg`, `litro` y `paquete`; cualquier otra se rechaza al publicar (decisión de Kelly, 6-dic, PL-DON-17; ninguna fuente externa la fija).
- `FechaLimite`: fecha y tipo. Si el rótulo solo trae mes y año (Res. 5109, num. 5.6.3 b, vida útil mayor de 3 meses), se registra el último día de ese mes, en línea con la leyenda «antes del final de…» (num. 5.6.3 e). Las fechas se comparan en hora de Colombia (UTC−5) al final del día. `[PENDIENTE: confirmar con el equipo]`.
- `VentanaRecogida`, `CondicionConservacion`, `DeclaracionDonante` y `CategoriaRef`, descritos en la tabla.

**Invariantes** (cada uno con su respaldo)

- I-LOT-1: no se publica un lote cuya fecha límite ya pasó, sea cual sea su tipo (RN-03; para `duracionMinima`, decisión del MVP P-DON-02).
- I-LOT-2: no se publica un lote fuera de las categorías admitidas (RN-03; decisión c de PL-DON-02).
- I-LOT-3: `plazoAprovechamiento ≤ fechaLimite` (decisión a de PL-DON-02; `fechas-consumo.md` §4.2), y al publicar el plazo es posterior a la hora actual: un lote con el plazo ya cumplido quedaría `Publicado` sin poder aparecer nunca en el catálogo (decisión de Kelly, 6-dic, PL-DON-19).
- I-LOT-4: `inicio < fin` en la ventana de recogida, y el fin no supera el plazo de aprovechamiento. Respaldo: RN-05 y el contrato de RES («la expiración no supera el cierre de la ventana ni el plazo de aprovechamiento»). Si no se cumple, la publicación se rechaza y la ventana no se recorta (decisión de Kelly, 6-dic, PL-DON-17). RES ya limita la reserva al menor de los dos, así que no cambia.
- I-LOT-5: `cantidad disponible = total − Σ comprometidas − Σ consumidas − no aprovechada − faltante`, y nunca es negativa. La fórmula se corrigió en PL-DON-03 (unidades que salen del catálogo) y en PL-DON-06, caso 2 (faltantes). Una asignación nueva no puede superar la cantidad disponible, ni siquiera con solicitudes concurrentes (RN-02).
- I-LOT-6: solo un lote elegible acepta una asignación nueva; un lote inelegible ofrece cantidad disponible cero (RN-05; contrato de RES).
- I-LOT-7: al comprometer, la misma `claveIdempotencia` para la misma reserva, con el mismo lote y la misma cantidad, devuelve la asignación ya creada; para la misma reserva con otro lote u otra cantidad se rechaza (RN-07). La misma clave con otra reserva es una asignación distinta: la clave es única por reserva, como en el contrato `GestionInventario` de la Fase 0 (contratos-frontera §2, «misma clave y misma reserva»), porque RES pasa la clave del cliente sin acotarla por organización (PL-DON-20). Liberar o consumir una asignación que ya no está `Comprometida` se rechaza como conflicto (`asignacion_no_comprometida`), así que nunca mueve el inventario dos veces; la idempotencia de esos reintentos la garantiza RES con su propia clave («una sola transición efectiva»). Alineado con el contrato `GestionInventario` de la Fase 0 de E2 (PL-DON-09).
- I-LOT-8: una asignación liberada (reserva cancelada o expirada) devuelve su cantidad al disponible solo si el lote sigue **vigente**; si el lote está `Cerrado`, `Vencido` o `Retirado`, la cantidad pasa a `cantidadNoAprovechada` y `InventarioLiberado` indica que no volvió al disponible (RN-04). En el MVP un lote `Cerrado` solo puede pasar a `Vencido` (I-LOT-15), así que esas unidades ya no se pueden entregar (PL-DON-09). `[PENDIENTE: al implementar la extensión del plazo (I-LOT-15, Posterior), decidir si lo liberado de un lote Cerrado debe volver al disponible]`.
- I-LOT-9: `cantidadConsumida ≤ cantidad` de la asignación. Al consumir, la asignación se cierra por la cantidad comprometida completa, y la diferencia (`cantidad − cantidadConsumida`) se suma a `cantidadFaltante`, sin volver al disponible. Al consumir, el lote siempre está **vigente**, sea `Publicado` o `Agotado` (§3.4). La recogida en RES y el cierre de la asignación en DON van en la misma transacción, y si uno de los dos falla se revierte la operación completa. Lo decidieron Kelly y Jose el 30-nov (P-DON-05, punto 1; opción B).
- I-LOT-10: RN-10 tiene dos efectos separados (decisión de Kelly, hallazgo D de PL-DON-02):
  - **Alertar.** Si el tipo es `vencimiento` o `duracionMinima`, el lote es elegible, tiene cantidad disponible mayor que cero y faltan menos de 5 días para la fecha límite, se alerta a los administradores y al donante. No aplica al tipo `estimada`. Los canales y la frecuencia están en §5.1. La alerta nunca bloquea.
  - **Priorizar.** El catálogo muestra primero los lotes con la fecha límite más próxima, para que se rescaten antes. Este orden aplica a todos los tipos, porque es una regla del catálogo y no la alerta de RN-10.
- I-LOT-11: la publicación exige la declaración del donante sobre la aptitud para consumo humano (RN-13 candidata; Ley 1990 art. 8 num. 2). Lo declarado no se presenta como certificado (RN-12).
- I-LOT-12: publicar no depende de la prevalidación de CUM. Si CUM no responde, el lote se publica igual con las invariantes I-LOT-1 a 11 (RN-09).
- I-LOT-13: todo cambio de cantidad o de estado emite un evento de dominio (§4) para la auditoría (RN-08).
- I-LOT-14: cuando el lote pasa a `Vencido` o `Retirado`, la cantidad disponible que le quede pasa a `cantidadNoAprovechada` (RN-03; I-LOT-5).
- I-LOT-15: el donante titular puede **extender el plazo** de un lote `Publicado`, `Agotado` o `Cerrado` (decisión de Kelly, PL-DON-03). El plazo nuevo debe ser posterior a la hora actual y no superar la fecha límite (I-LOT-3), y debe venir con una ventana de recogida nueva que cumpla I-LOT-4. Las reservas que ya expiraron en RES no se reactivan; las unidades quedan disponibles para reservas nuevas. **Prioridad: `Posterior`** (decisión de Kelly, 29-nov). En el MVP, un lote `Cerrado` solo puede pasar a `Vencido`.
- Sin regla de respaldo: los demás datos del lote solo se editan en `Borrador`, y editar un lote publicado queda como `Posterior`. La única excepción es la extensión del plazo (I-LOT-15). *Decisión de modelado, no regla de negocio.*

### 3.2 `Donacion` (raíz)

Agrupa los lotes que un donante publica a la vez (`AGENTS.md` §3). Es un agregado aparte para que publicar o reservar un lote no bloquee los demás.

| Elemento | Tipo | Descripción |
|---|---|---|
| `id` | Identificador | Único |
| `donante` | VO `OrganizacionRef` | Id de la organización donante en IAM |
| `puntoRecogida` | VO `PuntoRecogida` | Dirección y municipio (piloto: Funza, Mosquera, Madrid) |
| `lotes` | Lista de identificadores | Referencias a `Lote` |
| `publicadaEn` | Fecha-hora UTC | Cuando se publicó el primer lote |

**Invariantes**

- I-DON-1: una donación tiene al menos un lote.
- I-DON-2: solo el donante titular publica o retira sus lotes; la habilitación del donante la decide IAM (RN-01, P-DON-01).

### 3.3 Datos de referencia: `Categoria`

No es un agregado transaccional. Es el catálogo de categorías del piloto, que mantiene el administrador.

| Código | Nombre | Tipo de fecha usual |
|---|---|---|
| CAT-01 | Panadería seca (sin rellenos refrigerados) | `estimada` (panadería de 24 horas) o `duracionMinima` |
| CAT-02 | Granos, cereales, harinas y pastas secas | `duracionMinima` |
| CAT-03 | Enlatados y conservas cerradas | `duracionMinima` |
| CAT-04 | Frutas y hortalizas frescas a temperatura ambiente | `estimada` |
| CAT-05 | Snacks y confitería empacados | `duracionMinima` o `estimada` (confitería de azúcares) |
| CAT-06 | Bebidas y lácteos UHT cerrados | `vencimiento` o `duracionMinima`, según el rótulo |

Excluidas del piloto: carnes, pescados, huevos, lácteos refrigerados, congelados, comidas preparadas y cualquier producto que exija refrigeración. Las categorías son una propuesta del equipo, no una norma (PL-DON-01).

### 3.4 Estados y transiciones

Generado con PL-DON-03. Como en RES, la elegibilidad se calcula con la hora del momento **dentro de la transacción**. El estado guardado lo actualiza un proceso cada hora, y una operación nunca confía en él si ya está desactualizado. Un lote es **vigente** si está `Publicado` o `Agotado`, la hora actual es **anterior** al plazo de aprovechamiento (desde ese instante deja de serlo, igual que `venceEn` en RES) y su fecha límite no ha pasado. Es **elegible** si además está `Publicado`. Comprometer exige un lote elegible; consumir, y liberar devolviendo unidades a la oferta, exige un lote vigente.

**Lote**

| # | Estado antes | Evento o comando | Condición | Estado después | Protege |
|---|---|---|---|---|---|
| T1 | `Borrador` | publicar | Fecha límite vigente, categoría admitida, plazo futuro y ≤ fecha límite, ventana válida, declaración aceptada y donante habilitado por IAM | `Publicado` (+ alerta si faltan menos de 5 días) | I-LOT-1, 2, 3, 4, 10, 11; P-DON-01 |
| T2 | `Publicado` | comprometer | La cantidad pedida ≤ disponible y el lote es elegible; deja el disponible en 0 | `Agotado` | I-LOT-5, 6 |
| T3 | `Publicado` | comprometer | La cantidad pedida ≤ disponible y el lote es elegible; queda disponible > 0 | `Publicado` | I-LOT-5, 6 |
| T4 | `Agotado` | liberar | El lote sigue vigente | `Publicado` (la cantidad vuelve al disponible) | I-LOT-8 (RN-04) |
| T5 | `Publicado` o `Agotado` | se alcanza el plazo de aprovechamiento | Quedan unidades sin consumir y la fecha límite no ha pasado | `Cerrado` (+ aviso de cierre al donante, §5.1) | I-LOT-6 |
| T6 | `Agotado` | se alcanza el plazo de aprovechamiento | Todas las unidades están consumidas | `Agotado` (final) | — |
| T7 (`Posterior`) | `Publicado` | retirar | Sin asignaciones `Comprometida` | `Retirado` (lo disponible pasa a no aprovechada) | I-DON-2, I-LOT-14; ver el caso 6 |
| T8 | `Cerrado` | liberar | — | `Cerrado`; la cantidad pasa a no aprovechada | I-LOT-6, I-LOT-8 |
| T9 (`Posterior`) | `Cerrado` | extender plazo (donante) | Plazo nuevo posterior a la hora actual y ≤ fecha límite, con ventana nueva | `Publicado` | I-LOT-3, 4, 15 |
| T10 (`Posterior`) | `Publicado` o `Agotado` | extender plazo (donante) | Mismas condiciones que T9, antes de que el lote se cierre | Sin cambio de estado; el plazo nuevo reemplaza al anterior | I-LOT-3, 4, 15 |
| T11 | `Cerrado` (o `Publicado` / `Agotado` si plazo = fecha límite) | pasa la fecha límite | Quedan unidades sin consumir | `Vencido` (lo disponible pasa a no aprovechada) | I-LOT-1, I-LOT-14 (RN-03) |
| T12 | `Vencido` o `Retirado` | liberar | — | Sin cambio; la cantidad pasa a no aprovechada | I-LOT-8 |

Son estados finales `Vencido`, `Retirado` y `Agotado` cuando no le quedan asignaciones comprometidas y ya pasó el plazo. `Cerrado` **no es final**: pasa a `Vencido` cuando llega la fecha límite (T11). Cuando se implemente la extensión (`Posterior`), el donante también podrá devolverlo a `Publicado` (T9). La edición o eliminación de un `Borrador` no se especificó (`Posterior`).

**Asignación**

| Estado antes | Comando (desde RES) | Estado después | Protege |
|---|---|---|---|
| — | comprometer | `Comprometida` | I-LOT-5, 6, 7 |
| `Comprometida` | liberar (reserva cancelada o expirada) | `Liberada` (final) | I-LOT-8 |
| `Comprometida` | consumir (recogida registrada) | `Consumida` (final) | I-LOT-9 |
| `Liberada` o `Consumida` | liberar o consumir de nuevo (el mismo comando repetido o uno distinto) | Rechazado como conflicto (`asignacion_no_comprometida`); sin cambio | I-LOT-7; regla de RES «una sola transición efectiva» |

**Casos borde**

1. **Reservas concurrentes que superan el disponible.** Lote `Publicado` con 40 unidades; llegan a la vez reservas de 30 y de 20. Cada `comprometer` bloquea la fila del lote dentro de la transacción, así que se ejecutan una después de otra. La primera deja 10 disponibles (T3). La segunda se rechaza porque pide más de lo disponible, sin ajustarse sola a 10. El lote sigue `Publicado`. Si fueran 40 y 40, la primera pasa a `Agotado` (T2) y la segunda se rechaza. → I-LOT-5 (RN-02).
2. **Lote agotado cuya asignación se libera.** `Agotado` → liberar → si el lote sigue vigente, pasa a `Publicado` y la cantidad vuelve al disponible (T4). Si el lote ya está `Cerrado`, `Vencido` o `Retirado`, la cantidad pasa a no aprovechada (T8, T12). No se repite la alerta, porque `alertado` ya está en verdadero. → I-LOT-8 (RN-04).
3. **El plazo de aprovechamiento vence antes que la fecha límite.** Ejemplo: galletas con «consumir preferentemente antes de 10-dic» y un plazo que vence el 7-dic a las 18:00. Desde esa hora el lote pasa a `Cerrado` (T5) y el donante recibe el aviso de cierre. El 10-dic pasa a `Vencido` (T11). Cuando exista la extensión (`Posterior`), si el donante acepta recibir recogidas hasta el 9-dic podrá extender el plazo, y el lote volverá a `Publicado` (T9). → I-LOT-3, I-LOT-6, I-LOT-15.
4. **El lote se cierra con asignaciones comprometidas.** No debería pasar: RES fija `venceEn` de la reserva sin superar el plazo de aprovechamiento, así que las reservas expiran antes o justo al mismo tiempo. Si el proceso de expiración de RES todavía no corrió, el lote igual es inelegible por la hora. El `liberar` que llegue después pasa la cantidad a no aprovechada (T8), porque en el MVP el lote `Cerrado` ya no puede volver a ofrecerse. → I-LOT-6, I-LOT-8.
5. **Recogida justo en el límite del plazo.** RES verifica la vigencia de la reserva dentro de la transacción. Como `venceEn` ≤ plazo y el fin de la ventana está excluido, una recogida registrada a la hora exacta del plazo la rechaza RES antes de llegar a DON. Si la recogida y la expiración compiten, solo una se hace efectiva: o se consume o se libera, nunca ambas. → I-LOT-4, I-LOT-7; regla de RES «una sola transición efectiva».
6. **Retiro con asignaciones comprometidas.** Opción (a): rechazar el retiro mientras haya asignaciones comprometidas, que es lo que muestra T7 y protege a la receptora que ya se organizó para recoger. Opción (b): permitir el retiro y que RES cancele las reservas al recibir `LoteRetirado`. Esto exige que RES consuma ese evento. → **Resuelto el 30-nov con Jose: opción (a).** DON rechaza el retiro voluntario mientras haya asignaciones `Comprometida`, y lo permite cuando ya no queda ninguna (T7).
7. **Liberación o consumo repetidos.** Si RES repite `liberar` o `consumir` sobre una asignación que ya no está `Comprometida`, DON lo rechaza como conflicto (`asignacion_no_comprometida`) y no mueve unidades dos veces. RES no reenvía ese comando porque su propia idempotencia devuelve el resultado ya registrado de la reserva. Solo `comprometer` es idempotente dentro de DON, por reserva y clave. → I-LOT-7 (RN-07).

**P-DON-05, punto 1 (resuelto el 30-nov): cantidad no entregada en una recogida parcial.** Ejemplo: se reservaron 30, el donante entregó 10 y la asignación pasa a `Consumida` con `cantidadConsumida = 10`. Kelly y Jose eligieron la **opción B**, con un campo propio para las faltantes: la asignación se cierra por las 30, se registran 10 entregadas y **20 faltantes** en `cantidadFaltante`, y esas 20 no vuelven al catálogo (I-LOT-9). Se conserva la comparación que sirvió para decidir:

| | Opción A: vuelven al disponible si el lote sigue vigente | Opción B (elegida): salen del catálogo |
|---|---|---|
| Transición | Vuelven al disponible, y si el lote estaba `Agotado` pasa a `Publicado` (como T4) | El lote no cambia de estado; las 20 pasan a `cantidadFaltante` |
| Efecto en I-LOT-5 | Ocurría por defecto con la fórmula anterior | Requirió agregar `− faltante` a la fórmula |
| Riesgo | Si el faltante fue porque **el donante no tenía las unidades** (RF-RES-04, «recogida parcial declarada por el donante»), el catálogo ofrece unidades que no existen | Si el faltante fue porque **la receptora no pudo llevarse todo**, se pierden unidades que sí existen |
| Mitigación posible | Que la recogida registre el **motivo** del faltante y que solo vuelvan al disponible si el motivo es «la receptora no recogió» | — |

En las dos opciones, **al consumir el lote siempre está vigente** (`Publicado` o `Agotado`; antes decía «elegible», término corregido en PL-DON-08): RES solo registra una recogida con la reserva vigente (RF-RES-04), y `venceEn` no supera el plazo de aprovechamiento (I-LOT-3, I-LOT-4). Por eso no se contemplan recogidas parciales en lotes `Cerrado`, `Vencido` o `Retirado`. Corregido en PL-DON-06: la versión anterior de esta tabla incluía esas ramas, que no pueden ocurrir. Lo detectó la Skill `spec-writer`, en su hallazgo C-1.

Riesgo aceptado con la opción B: si la receptora no pudo llevarse todo, esas unidades sí existían y no vuelven al catálogo. Registrar el motivo del faltante queda como mejora `Posterior`, para acordar con RES.

**Hallazgos de esta tarea**

- **I-LOT-5 estaba incompleto.** Si una cantidad liberada de un lote inelegible «sale del catálogo» (I-LOT-8), la fórmula `disponible = total − comprometidas − consumidas` deja de cuadrar. Se agregó `cantidadNoAprovechada` al lote y se corrigió I-LOT-5 (decisión de Kelly, 29-nov).
- **El nombre `Vencido` se prestaba a confusión** (caso 3): el lote dejaba de ser aprovechable al cumplirse el plazo, aunque el alimento no hubiera vencido. Decisión de Kelly (29-nov): `Vencido` queda solo para cuando pasa la **fecha límite**. Se agrega `Cerrado` para cuando se cumple el **plazo de aprovechamiento**, y el donante puede extender ese plazo (I-LOT-15; T9 y T10).

## 4. Eventos de dominio

`[PENDIENTE: nombres y carga útil por acordar con Jose (RES) y David (CUM) en el contrato de eventos de docs/architecture/]`

### 4.1 Emitidos

| Evento | Cuándo | Lo consume |
|---|---|---|
| `LotePublicado` | Al publicar un lote | CUM (auditoría) |
| `LoteModificado` | Al editar un lote (`Posterior`) | CUM |
| `LoteRetirado` | Al retirarlo el donante | CUM, RES |
| `LoteCerrado` | Al cumplirse el plazo de aprovechamiento (T5) | CUM, RES, Notificaciones |
| `PlazoExtendido` | Al extender el plazo el donante (T9, T10) | CUM, RES |
| `LoteVencido` | Al pasar la fecha límite (T11) | CUM, RES |
| `InventarioComprometido` | Al crear una asignación | CUM |
| `InventarioLiberado` | Al liberar una asignación, indicando si volvió al disponible | CUM |
| `InventarioConsumido` | Al consumir una asignación, con la cantidad entregada y la faltante | CUM |
| `AlertaVencimientoEmitida` | Al disparar I-LOT-10 | Notificaciones, CUM |

Los tres primeros son los que CUM ya espera (`domain.md` de CUM §5.1). Los demás son nuevos y hay que acordarlos con David (P-DON-04).

### 4.2 Consumidos

DON no se suscribe a eventos. RES le pide los cambios de inventario por el puerto `GestionInventario`, dentro de la misma transacción (§5).

## 5. Contratos con otros contextos

| Puerto | Dirección | Contexto | Descripción |
|---|---|---|---|
| `GestionInventario` | Entrada | RES | `comprometer(loteId, reservaId, cantidad, claveIdempotencia) → Asignacion` · `liberar(asignacionId)` · `consumir(asignacionId, cantidadEntregada)`. Devuelven la cantidad, la unidad y la referencia estable. Se ejecutan en la misma transacción PostgreSQL que la operación de RES (monolito), y DON valida elegibilidad, ventana y saldo al comprometer. Al consumir, valida que el lote esté vigente. La recogida en RES y el cierre de la asignación en DON son atómicos: si uno falla, se revierte todo (acordado con Jose el 30-nov). Parte de lo que RES ya propuso |
| `ConsultaCatalogo` | Entrada | API, RES | Lotes elegibles con cantidad disponible > 0, con filtros por municipio, categoría y disponibilidad (cantidad mínima disponible) (propuesta §5). La consulta cualquier usuario autenticado (PL-DON-17) |
| `ConsultaLotesDonante` | Entrada | API | Lotes de la organización del donante en todos los estados, con sus cantidades y el motivo de los `Borrador` (RF-DON-10) |
| `CatalogoCategorias` | Entrada (solo lectura) | CUM | Categorías admitidas y si requieren cadena de frío. Es el puerto que CUM ya definió |
| `HabilitacionDonante` | Salida | IAM | Indica si un usuario puede publicar en nombre de una organización. Criterio (P-DON-01, decidido el 7-dic): membresía activa con perfil Donante en una organización `Verificada`; lo evalúa IAM con la acción `PUBLICAR` (PR #16). Con `AUTENTICACION=fake` se simula con `AutorizacionFake`. DON autoriza antes de abrir su transacción; si IAM suspende la organización entre la autorización y el guardado, la publicación se completa. Se acepta esa ventana porque publicar no compromete inventario (decisión de Kelly del 7-dic, revisión de ADR-006) |
| `Prevalidador` | Salida (opcional) | CUM | `prevalidar(loteDeclarado)`. Es consultivo: su resultado no bloquea y su falla no impide publicar (RN-09) |
| `Notificador` | Salida | Infraestructura | Envía la alerta de RN-10 a los administradores y al donante, según §5.1 |

### 5.1 Política de alertas de vencimiento (RN-10)

*Propuesta del modelo, ajustada al alcance del MVP (frontend web mínimo y apps móviles fuera, `propuesta.md` §5). La confirmó Kelly el 29-nov, con el recordatorio final incluido.* Aplica a los mismos lotes que la alerta de I-LOT-10: tipos `vencimiento` y `duracionMinima`.

**Canales**

| Canal | Destinatario | Alcance |
|---|---|---|
| Notificación en la plataforma (bandeja de avisos de la web) | Donante y administradores | MVP. Es el canal principal: siempre queda registrada, aunque falle el correo |
| Correo electrónico | Donante (un correo por lote) y administradores (resumen diario) | MVP |
| *Push* del navegador, SMS o WhatsApp | — | `Posterior`. Tienen costo o requieren una app, que está fuera del MVP |

**Momentos y frecuencia**

| Momento | Qué se envía | Frecuencia |
|---|---|---|
| Al publicar un lote al que ya le faltan menos de 5 días | Alerta inmediata al donante (plataforma y correo) | Una vez por lote |
| Al cruzar el umbral de 5 días después de publicado | Alerta al donante (plataforma y correo) | Una vez por lote. Un proceso revisa los lotes **cada hora** |
| Resumen para administradores | Lista de lotes alertados con cantidad disponible mayor que cero | **Un correo diario a las 07:00 (hora de Colombia)**, más la bandeja de la plataforma en tiempo real |
| Recordatorio final | Aviso al donante 24 horas antes de la fecha límite, si el lote sigue con cantidad disponible | Una vez por lote. Lo revisa el mismo proceso de cada hora |
| Aviso de cierre | Al pasar el lote a `Cerrado` con unidades sin entregar: aviso al donante (plataforma y correo) con la cantidad pendiente. La opción de extender el plazo se agrega al aviso cuando exista esa función (`Posterior`) | Una vez por cierre. Aplica a **todos los tipos** de fecha, porque no es la alerta de RN-10. Propuesta del modelo, confirmada por Kelly el 29-nov |

**Reglas de envío**

- No se envían alertas ni recordatorios de un lote `Agotado`, `Cerrado`, `Vencido` o `Retirado`, ni de uno con cantidad disponible cero. Si el donante extiende el plazo, el recordatorio final puede enviarse si aún no se envió.
- Los campos `alertado` y `recordado` del lote evitan avisos repetidos. Volver a publicar o reintentar no duplica el aviso (RN-07).
- Si el correo falla, se reintenta hasta 3 veces. La notificación en la plataforma queda igual, y la falla no afecta la publicación ni las reservas (en el mismo espíritu que RN-09).
- Cada alerta emite `AlertaVencimientoEmitida` para la auditoría de CUM (RN-08).

## 6. Decisiones de modelado

| Decisión | Motivo |
|---|---|
| `Lote` es la raíz transaccional y `Donacion` es otro agregado | Cada reserva toca un solo lote. Un agregado pequeño evita que dos reservas sobre lotes distintos de la misma donación compitan por el mismo bloqueo (RN-02) |
| La asignación vive dentro del lote | El saldo y las asignaciones cambian juntos en una sola transacción; así I-LOT-5 nunca se rompe |
| Fecha límite con tipo, separada del plazo de aprovechamiento | Sigue la Res. 5109 de 2005 y la investigación de `fechas-consumo.md` |
| El estado «parcialmente reservado» no existe | Se deduce del saldo. Un estado adicional duplicaría la información y podría desincronizarse |
| Lo declarado por el donante se guarda como declaración | La plataforma no certifica (RN-12) y la responsabilidad queda trazable |

## 7. Pendientes

- P-DON-05, punto 1 **resuelto** (30-nov, Kelly y Jose): la cantidad no entregada en una recogida parcial va a `cantidadFaltante` y no vuelve al catálogo (I-LOT-9). Se aplicó con la Skill `spec-writer`, caso 2.
- Resueltos con Jose el 30-nov: la recogida y el cierre de la asignación son atómicos; el retiro con reservas activas se rechaza (caso 6); la carga del compromiso queda en 20 RPS, igual que en RES.
- `[PENDIENTE: acordar con Jose]` Resto de P-DON-05: la firma de `GestionInventario` y los casos borde 4 y 5 de §3.4. I-LOT-4 lo decidió Kelly el 6-dic (rechazar sin recortar, PL-DON-17); falta informarlo a Jose, aunque no cambia RES. Registrar el motivo del faltante queda `Posterior`.
- Resuelto el 7-dic, P-DON-01: el donante debe estar verificado para publicar (organización `Verificada` con membresía activa de perfil Donante). Lo decidió Kelly con la implementación de IAM (PR #16); RN-01 de `propuesta.md` §7 («publicar o reservar») queda como la lectura vigente.
- `[PENDIENTE: equipo]` Hora de corte de la fecha límite. La lista de unidades admitidas quedó decidida el 6-dic (§3.1, PL-DON-17).
- `[PENDIENTE: David]` P-DON-04: que CUM consuma los eventos de inventario nuevos (§4.1) y que use `fechaLimite` con su tipo, en lugar de una sola «fecha de vencimiento», en `LoteDeclarado` y en R-PRE-1/R-PRE-3.
