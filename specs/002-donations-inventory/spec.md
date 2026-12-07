# Especificación: Donaciones e inventario (DON) — Entrega 2

**Rama**: `feature/donations-inventory-sdd`

**Creada**: 2026-12-06

**Estado**: Borrador

**Entrada**: descripción del usuario: "DON para la Entrega 2: publicar una donación con lotes, catálogo con
filtros y prioridad por fecha límite, y el adaptador real del puerto GestionInventario (comprometer,
liberar, consumir) que RES ya consume. Referencia los RF-DON de la Entrega 1 sin copiarlos."

**Fuente de verdad del dominio:** `docs/specs/donations-inventory/` (`domain.md`, `requirements.md`,
`scenarios.feature`). Esta spec define **qué parte** del contexto se construye en la Entrega 2 y la
referencia por ID (`RF-DON-NN`, `NFR-DON-NN`, `RN-NN`, `ESC-DON-NN`, invariantes `I-LOT-NN` /
`I-DON-N`, transiciones `T1`–`T12` de `domain.md` §3.4). Si algo aquí contradice esos archivos,
mandan ellos y se corrige esta spec.

## Escenarios de usuario y pruebas *(obligatorio)*

### Historia de usuario 1 - RES compromete, libera y consume inventario real (Prioridad: P1)

Cuando una receptora reserva, cancela, deja expirar o recoge, RES le pide a DON, dentro de su misma
operación, comprometer, liberar o consumir unidades de un lote. DON garantiza que ninguna reserva
supere el disponible aunque lleguen a la vez, que un reintento con la misma clave no comprometa dos
veces y que cada cambio de cantidad quede como evento para la auditoría, todo o nada con la
operación de RES.

**Por qué esta prioridad**: RES ya consume este puerto en `develop` contra el *fake*; sin el adaptador
real no hay integración (Fase 2, orden IAM → DON → RES → CUM) ni prueba de punta a punta. Es lo que
protege RN-02.

**Prueba independiente**: sembrar lotes publicados directamente y ejecutar las tres operaciones del
puerto con una unidad de trabajo de prueba, sin RES ni HTTP; incluye una prueba concurrente contra
PostgreSQL.

**Escenarios de aceptación** (RF-DON-02, RF-DON-03, RF-DON-04):

1. ESC-DON-08: **Dado** un lote elegible con 40 disponibles, **Cuando** RES compromete 30 para
   "R-01" con "k-01", **Entonces** se crea una asignación `Comprometida` de 30, quedan 10 y se registra
   `InventarioComprometido` (T3).
2. ESC-DON-09: **Dado** un lote con 40 disponibles, **Cuando** llegan a la vez compromisos de 30 y 20, **Entonces**
   uno pasa y el otro se rechaza con `inventario_insuficiente`, sin ajustarse solo (caso borde 1).
3. ESC-DON-10: **Dado** un lote con 40 disponibles, **Cuando** se comprometen 40, **Entonces** el lote pasa a
   `Agotado` (T2).
4. ESC-DON-11: **Dado** un lote cuyo plazo de aprovechamiento ya se cumplió pero su estado guardado
   sigue `Publicado`, **Cuando** RES compromete, **Entonces** se rechaza con `lote_no_elegible`.
5. ESC-DON-12 y ESC-DON-13: **Dado** un compromiso hecho con "k-01", **Cuando** se repite igual,
   **Entonces** se devuelve la misma asignación; **Cuando** se repite con otra cantidad, **Entonces** se
   rechaza como conflicto y el disponible no cambia (I-LOT-7). ESC-DON-54: **Cuando** se usa
   "k-01" para otra reserva, **Entonces** se crea una asignación distinta.
6. ESC-DON-14, 15 y 16: **Dado** una asignación `Comprometida`, **Cuando** RES la libera, **Entonces**
   vuelve al disponible si el lote es vigente (T4) o pasa a no aprovechada si el lote ya no
   es vigente por la hora (T8, T12; en E2 no existen los estados `Cerrado` ni `Vencido`, ver
   Supuestos), y `InventarioLiberado` indica cuál de los dos ocurrió.
7. ESC-DON-17 y ESC-DON-19: **Dado** una asignación ya liberada o consumida, **Cuando** se libera o
   consume de nuevo, **Entonces** se rechaza con `asignacion_no_comprometida` y no se emite un segundo
   evento.
8. ESC-DON-18, 20 y 41: **Dado** una asignación `Comprometida` de 30 en un lote vigente, **Cuando**
   RES consume 10, **Entonces** se cierra por 30 con 10 entregadas y 20 faltantes que no vuelven al
   disponible (I-LOT-9); consumir más de 30 se rechaza.
9. ESC-DON-42: **Dado** un consumo dentro de la operación de RES, **Cuando** RES falla después,
   **Entonces** se revierte todo y la asignación sigue `Comprometida`, sin evento emitido.

---

### Historia de usuario 2 - El donante publica una donación con sus lotes (Prioridad: P1)

Un donante habilitado publica una donación con un punto de recogida y uno o más lotes. Cada lote
queda `Publicado` solo si cumple las invariantes de publicación; si alguno falla, el donante recibe
el motivo. La publicación nunca espera la prevalidación de CUM: el donante la pide antes a CUM si
quiere, y DON publica con sus propias invariantes aunque CUM no responda.

**Por qué esta prioridad**: sin lotes publicados no hay catálogo ni reservas; es el inicio del flujo de
punta a punta.

**Prueba independiente**: publicar con el *fake* de autorización de IAM y verificar estado, motivos de
rechazo y el evento `LotePublicado`, sin CUM.

**Escenarios de aceptación** (RF-DON-01, RF-DON-10):

1. ESC-DON-01: **Dado** un donante habilitado y un lote válido, **Cuando** publica, **Entonces** el lote
   queda `Publicado` y se registra `LotePublicado` (T1).
2. ESC-DON-02 y ESC-DON-03: **Dado** una fecha límite ya pasada de tipo `vencimiento` o
   `duracionMinima`, **Cuando** publica, **Entonces** se rechaza (I-LOT-1).
3. ESC-DON-04: categoría fuera de CAT-01..CAT-06 → rechazo (I-LOT-2).
4. ESC-DON-05: plazo de aprovechamiento posterior a la fecha límite → rechazo (I-LOT-3).
5. ESC-DON-06: sin la declaración de aptitud → rechazo (I-LOT-11).
6. ESC-DON-07: **Dado** que CUM no responde, **Cuando** publica un lote válido, **Entonces** queda
   `Publicado` sin esperar la prevalidación (I-LOT-12, RN-09).
7. ESC-DON-49: **Dado** un actor que IAM no autoriza a publicar por esa organización, **Cuando** publica,
   **Entonces** se niega sin crear la donación (I-DON-2; el criterio lo decide IAM, P-DON-01).
8. ESC-DON-48: **Dada** una donación con tres lotes en la que solo el segundo tiene la fecha límite pasada,
   **Cuando** el donante la publica, **Entonces** el primero y el tercero quedan `Publicado` con su
   `LotePublicado`, el segundo queda en `Borrador` con el motivo (I-LOT-1) y no aparece en el
   catálogo, y la respuesta informa el estado de cada lote (T1 lote por lote).
9. ESC-DON-44: **Dado** un lote con plazo de aprovechamiento "2026-12-08 18:00" y ventana de recogida de
   "2026-12-08 08:00" a "2026-12-08 20:00", **Cuando** el donante lo publica, **Entonces** el lote
   queda en `Borrador` con el motivo de ventana inválida (I-LOT-4); lo mismo si el inicio de la
   ventana no es anterior a su fin.
10. ESC-DON-45: **Dado** un lote con unidad "kilos", **Cuando** el donante lo publica, **Entonces** queda en
    `Borrador` con el motivo de unidad no admitida; con unidad "kg" se publica.
11. ESC-DON-47 (RF-DON-10): **Dado** un donante con un lote `Publicado` de 40 unidades, 30 comprometidas, y otro en
    `Borrador` por fecha límite pasada, **Cuando** consulta sus lotes, **Entonces** ve los dos con su
    estado, el primero con 10 disponibles y 30 comprometidas y el segundo con su motivo; no ve lotes
    de otras organizaciones.
12. ESC-DON-53: **Dado** un lote cuyo plazo de aprovechamiento ya se cumplió al publicar, **Cuando** el
    donante lo publica, **Entonces** queda en `Borrador` con el motivo de plazo vencido (I-LOT-3).

---

### Historia de usuario 3 - La receptora consulta el catálogo priorizado (Prioridad: P2)

Cualquier usuario autenticado (receptora, donante o administrador) ve los lotes elegibles con
disponible mayor que cero, filtrando por municipio, categoría y cantidad mínima disponible, ordenados por la
fecha límite más próxima.

**Por qué esta prioridad**: es la entrada a la reserva, pero RES puede probarse con identificadores de
lote conocidos; por eso va después del puerto y la publicación.

**Prueba independiente**: sembrar lotes en distintos estados, municipios y fechas y comparar el
resultado y su orden.

**Escenarios de aceptación** (RF-DON-05):

1. ESC-DON-21: filtro "Funza" + "CAT-01" → muestra L-02 y luego L-01; no muestra L-03 (0
   disponibles) ni L-04 (otro municipio).
2. ESC-DON-22: lotes `Cerrado`, `Vencido`, `Retirado` y `Borrador` no aparecen.
3. ESC-DON-50: **Dado** un lote `Publicado` cuyo plazo ya se cumplió aunque su estado guardado no cambió,
   **Cuando** se consulta, **Entonces** no aparece (elegibilidad por la hora, `domain.md` §3.4).
4. ESC-DON-51: **Dado** un donante autenticado que acaba de publicar un lote válido, **Cuando** consulta el
   catálogo, **Entonces** ve su lote; una petición sin autenticar se rechaza.
5. ESC-DON-46: **Dado** dos lotes elegibles en "Funza" con 8 y 25 unidades disponibles, **Cuando** una
   receptora filtra por disponibilidad con un mínimo de 10, **Entonces** solo ve el de 25.

---

### Historia de usuario 4 - CUM consulta las categorías admitidas (Prioridad: P3)

CUM necesita las categorías admitidas para su regla R-PRE-2. DON las expone en modo solo lectura
para que CUM no mantenga una copia.

**Por qué esta prioridad**: CUM ya funciona con una lista provisional; esto elimina la duplicación.

**Prueba independiente**: consultar las categorías y comprobar CAT-01..CAT-06 con nombre y que ninguna
requiere cadena de frío (`domain.md` §3.3).

**Escenarios de aceptación** (RF-DON-11):

1. ESC-DON-52: **Dadas** las categorías del piloto, **Cuando** CUM las consulta, **Entonces** recibe CAT-01 a CAT-06,
   cada una con su nombre y la indicación de que no requiere cadena de frío.

---

### Historia de usuario 5 - Alerta de vencimiento al publicar y bandeja de avisos (Prioridad: P2)

Si el donante publica un lote de tipo `vencimiento` o `duracionMinima` al que le faltan menos de
5 días para la fecha límite, el sistema lo alerta de inmediato. La alerta queda en la bandeja de
avisos de la plataforma, donde la ven el donante y los administradores, y se registra para la
auditoría de CUM. La alerta nunca bloquea la publicación.

**Por qué esta prioridad**: cumple la parte esencial de RN-10 (rescatar a tiempo lo que está por
vencer) con lo que ya existe: el evento `AlertaVencimientoEmitida` está en el catálogo v1. No es
necesaria para la prueba de punta a punta, por eso va después del inventario y la publicación.

**Prueba independiente**: publicar lotes con distintos tipos y fechas límite y revisar la bandeja
del donante y de los administradores y los eventos registrados, sin correo.

**Escenarios de aceptación** (RF-DON-06, I-LOT-10 "alertar", `domain.md` §5.1):

1. ESC-DON-23 (parte de plataforma): **Dado** un lote válido de "CAT-06" de tipo `vencimiento` al
   que le faltan menos de 5 días, **Cuando** el donante lo publica, **Entonces** el donante tiene una
   alerta de vencimiento en su bandeja, la alerta queda en la bandeja de los administradores y se
   registra `AlertaVencimientoEmitida`.
2. **Dado** un lote de tipo `estimada` al que le faltan menos de 5 días, **Cuando** se publica,
   **Entonces** no se genera alerta (I-LOT-10, igual que ESC-DON-25).
3. **Dado** un lote al que le faltan más de 5 días, **Cuando** se publica, **Entonces** no se genera
   alerta y el lote sigue sin alertar.
4. **Dado** un donante, **Cuando** consulta su bandeja, **Entonces** ve solo los avisos de sus
   propios lotes; un administrador ve los de todos.

---

### Historia de usuario 6 - Revisión horaria: alerta al cruzar el umbral y recordatorio final (Prioridad: P3)

Cada hora, un proceso revisa los lotes publicados: alerta a los que acaban de cruzar el umbral de
5 días y envía el recordatorio final a los que les quedan menos de 24 horas para la fecha límite y
siguen con unidades disponibles. Cada aviso se envía una sola vez por lote, aunque el proceso corra
de nuevo o una ejecución falle.

**Por qué esta prioridad**: completa la alerta de RN-10 para los lotes publicados con tiempo, pero
la plataforma funciona sin ella. Se intenta en E2 después de la historia 5.

**Prueba independiente**: ejecutar la revisión con una hora controlada sobre lotes sembrados y
contar los avisos en la bandeja y los eventos registrados.

**Escenarios de aceptación** (RF-DON-06, NFR-DON-02):

1. ESC-DON-24: **Dado** un lote de tipo `duracionMinima` con 20 disponibles que cruza el umbral de
   5 días, **Cuando** la revisión corre dos veces seguidas, **Entonces** el donante recibe
   exactamente 1 alerta.
2. ESC-DON-25: **Dado** un lote de tipo `estimada` cerca de su fecha límite, **Cuando** corre la
   revisión, **Entonces** no se genera alerta.
3. ESC-DON-26 (parte de plataforma): **Dado** un lote de tipo `vencimiento` ya alertado, con 5
   disponibles y menos de 24 horas para la fecha límite, **Cuando** corre la revisión, **Entonces**
   el donante recibe 1 recordatorio final en su bandeja, y en las revisiones siguientes no recibe
   otro.
4. ESC-DON-40: **Dado** que la revisión de las 10:00 falló y un lote cruzó el umbral a las 09:30,
   **Cuando** corre la revisión de las 11:00, **Entonces** el donante recibe exactamente 1 alerta,
   menos de 2 horas después del cruce.
5. **Dado** un lote con 0 disponibles o cuyo plazo de aprovechamiento ya se cumplió, **Cuando** corre
   la revisión, **Entonces** no se genera alerta ni recordatorio (`domain.md` §5.1, reglas de envío).

### Casos borde

- Compromisos concurrentes sobre el mismo lote: se atienden uno tras otro; ninguno deja el
  disponible negativo (caso borde 1, I-LOT-5).
- Compromisos sobre lotes distintos de la misma donación no se bloquean entre sí (`domain.md` §6).
- Misma clave de idempotencia y misma reserva con otro lote u otra cantidad: conflicto, sin mover
  inventario. La misma clave con otra reserva es un compromiso distinto (ESC-DON-54).
- Cantidad cero o negativa al comprometer, o entrega negativa al consumir: `cantidad_invalida`.
- Lote o asignación inexistente: `lote_no_encontrado` / `asignacion_no_encontrada`.
- Lote `Agotado` y vigente: admite consumir (RF-DON-04) y, al liberar, vuelve a `Publicado` (T4).
- Liberar con el plazo cumplido pero el estado guardado aún `Publicado`/`Agotado`: se trata como no
  vigente por la hora y va a no aprovechada.
- Publicación de una donación con un lote inválido entre varios válidos: se publican los válidos y
  el inválido queda en `Borrador` con su motivo (historia 2, escenario 8).
- Todos los lotes de la donación son inválidos: la donación queda registrada con sus lotes en
  `Borrador`, sin fecha de publicación, sin eventos y sin nada en el catálogo.
- Caída de PostgreSQL durante cualquier operación: respuesta rápida de no disponible y ningún
  compromiso duplicado al reintentar (NFR-DON-02, ESC-DON-38; Fase 0).
- Un lote cruza a la vez el umbral de 5 días y el de 24 horas (p. ej. se publicó hace poco con
  fecha límite al día siguiente y aún no tiene alerta): primero la alerta y, si sigue cumpliendo,
  el recordatorio; cada uno una sola vez.
- Dos ejecuciones de la revisión horaria se solapan: ningún lote recibe la misma alerta dos veces.
- La revisión horaria falla a mitad de camino: los lotes ya avisados no se repiten y los pendientes
  se avisan en la siguiente ejecución (ESC-DON-40).
- Un lote alertado que se agota y luego vuelve a `Publicado` por una liberación (T4) no se alerta
  de nuevo (caso borde 2 de `domain.md` §3.4).

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001** (RF-DON-01, I-LOT-1..4, I-LOT-11, T1): El sistema DEBE permitir al donante publicar una
  donación con punto de recogida (municipio del piloto) y al menos un lote (I-DON-1). Cada lote DEBE
  evaluarse por separado: pasa a `Publicado` si cumple las invariantes y, si no, queda en `Borrador`
  con su motivo, sin impedir la publicación de los demás lotes de la donación. La respuesta DEBE
  informar el estado y el motivo de cada lote. Para I-LOT-4, la ventana de recogida DEBE tener
  inicio anterior al fin y un fin que no supere el plazo de aprovechamiento; si no, se rechaza sin
  recortarla. Para I-LOT-3, el plazo de aprovechamiento DEBE ser posterior a la hora de
  publicación. La unidad DEBE ser una de `unidad`, `kg`, `litro` o `paquete`; otra se rechaza con
  su motivo.
- **FR-002** (I-DON-2, P-DON-01): El sistema DEBE consultar a IAM si el actor puede publicar por la
  organización donante y negar la publicación si no.
- **FR-003** (I-LOT-12, RN-09): La publicación NO DEBE invocar ni esperar la prevalidación de CUM.
- **FR-004** (RF-DON-05, I-LOT-10 "priorizar"): El sistema DEBE ofrecer a cualquier usuario
  autenticado (receptora, donante o administrador) el catálogo de lotes elegibles con disponible
  > 0, con filtros opcionales por municipio, por categoría y por disponibilidad (cantidad mínima de
  unidades disponibles, comparada en la unidad de cada lote), ordenado por fecha límite ascendente
  sin importar su tipo, y paginado.
- **FR-005** (§3.4): La elegibilidad y la vigencia DEBEN calcularse con la hora del momento (fechas
  límite en hora de Colombia, al final del día) y no con el estado guardado.
- **FR-006** (RF-DON-02, RN-02, I-LOT-5, I-LOT-6): DON DEBE implementar `comprometer` del contrato
  `GestionInventario` dentro de la unidad de trabajo de quien llama, con bloqueo del lote, validando
  elegibilidad y saldo, sin ajustar la cantidad, y pasando el lote a `Agotado` si el disponible
  queda en 0.
- **FR-007** (I-LOT-7, ESC-DON-12/13/54): `comprometer` DEBE ser idempotente por reserva y clave:
  la misma clave para la misma reserva, con el mismo lote y la misma cantidad, devuelve la
  asignación original; para la misma reserva con otro lote u otra cantidad DEBE rechazarse como
  conflicto. La misma clave con otra reserva es un compromiso distinto.
- **FR-008** (RF-DON-03, I-LOT-8, T4/T8/T12): `liberar` DEBE devolver la cantidad al disponible solo
  si el lote es vigente (y pasar `Agotado` → `Publicado`); si no, DEBE sumarla a la cantidad no
  aprovechada, e informar `volvioAlDisponible`.
- **FR-009** (RF-DON-04, I-LOT-9): `consumir` DEBE exigir un lote vigente y una entrega ≤ la
  comprometida, cerrar la asignación por la cantidad comprometida y registrar la diferencia como
  faltante sin devolverla al disponible.
- **FR-010** (I-LOT-7, PL-DON-09): Liberar o consumir una asignación que ya no está `Comprometida`
  DEBE rechazarse con `asignacion_no_comprometida`, sin mover inventario ni emitir evento.
- **FR-011** (I-LOT-13, RN-08): Cada publicación, compromiso, liberación y consumo DEBE registrar su
  evento del catálogo v1 (`LotePublicado`, `InventarioComprometido`, `InventarioLiberado`,
  `InventarioConsumido`) en la misma transacción que el cambio.
- **FR-012** (contratos-frontera §2): Los rechazos DEBEN usar los códigos del contrato
  (`lote_no_encontrado`, `lote_no_elegible`, `lote_no_vigente`, `inventario_insuficiente`,
  `cantidad_invalida`, `asignacion_no_encontrada`, `asignacion_no_comprometida`) más el de
  reutilización de clave que se agregue al contrato (FR-007).
- **FR-013** (RF-DON-11, `domain.md` §5): DON DEBE exponer a CUM, en solo lectura, las categorías admitidas con
  su nombre y si requieren cadena de frío.
- **FR-014** (RF-DON-06, I-LOT-10 "alertar"): Al publicar un lote de tipo `vencimiento` o
  `duracionMinima` al que le faltan menos de 5 días para la fecha límite, el sistema DEBE generar
  una alerta de vencimiento para el donante y los administradores, marcar el lote como alertado y
  registrar `AlertaVencimientoEmitida` en la misma transacción que la publicación. El tipo
  `estimada` no se alerta. La alerta NO DEBE impedir ni retrasar la publicación.
- **FR-015** (`domain.md` §5.1, canal "notificación en la plataforma"): El sistema DEBE guardar cada
  alerta y recordatorio en una bandeja de avisos. El donante DEBE poder consultar los avisos de sus
  lotes y el administrador, los de todos.
- **FR-016** (RF-DON-06, `domain.md` §5.1): Un proceso DEBE revisar cada hora los lotes elegibles
  con disponible > 0 y de tipo `vencimiento` o `duracionMinima`, y generar (a) la alerta de los que
  cruzaron el umbral de 5 días y aún no la tienen y (b) el recordatorio final de los que tienen
  menos de 24 horas para la fecha límite y aún no lo tienen. Cada aviso registra
  `AlertaVencimientoEmitida` con su tipo de alerta.
- **FR-017** (RN-07, NFR-DON-02): Cada lote DEBE recibir como máximo una alerta y un recordatorio,
  aunque la revisión se repita, se solape o falle; una ejecución fallida se recupera en la
  siguiente sin duplicar, y ningún aviso llega más de 2 horas después de cumplirse su condición.
- **FR-018** (`domain.md` §5.1, reglas de envío): No se DEBEN generar alertas ni recordatorios de
  lotes no elegibles por la hora (plazo de aprovechamiento cumplido o fecha límite pasada) ni de
  lotes con disponible cero.
- **FR-019** (RF-DON-10, I-DON-2): El donante DEBE poder consultar los lotes de su organización en
  todos los estados, con cantidad total, disponible, comprometida, entregada, faltante y no
  aprovechada, y el motivo de los que están en `Borrador`. NO DEBE ver lotes de otras
  organizaciones. Es solo lectura: editar o eliminar un `Borrador` sigue siendo `Posterior`.

### Entidades clave

- **Donacion** (`domain.md` §3.2): agrupa los lotes de un donante con su punto de recogida.
- **Lote** (`domain.md` §3.1): raíz transaccional con categoría, cantidad total y unidad, peso
  unitario, fecha límite con tipo, plazo de aprovechamiento, ventana de recogida, conservación,
  declaración, cantidades no aprovechada y faltante, y estado.
- **Asignacion** (`domain.md` §3.1): compromiso de unidades de un lote para una reserva de RES, con
  clave de idempotencia y estado `Comprometida`/`Liberada`/`Consumida`.
- **Categoria** (`domain.md` §3.3): dato de referencia CAT-01..CAT-06.
- **Aviso**: entrada de la bandeja de la plataforma (`domain.md` §5.1): lote, donante, tipo
  (alerta de vencimiento o recordatorio final), fecha y destinatarios (el donante y los
  administradores). Los indicadores `alertado` y `recordado` del lote evitan repetirlo.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: En la prueba de concurrencia, 0 compromisos superan el disponible y la suma de lo
  comprometido nunca excede el total del lote (RN-02).
- **SC-002**: Al repetir cualquier compromiso con su clave, 0 asignaciones duplicadas; al repetir
  liberar o consumir, 0 movimientos dobles de inventario.
- **SC-003**: Tras cada operación de las pruebas, se cumple I-LOT-5 (disponible = total −
  comprometidas − consumidas − no aprovechada − faltante) en el 100 % de los casos.
- **SC-004**: Cada cambio de cantidad o estado de las pruebas produce exactamente un evento del
  catálogo, y ninguno cuando la operación se revierte.
- **SC-005**: RES pasa sus pruebas existentes de reserva, cancelación, expiración y recogida al
  cambiar el *fake* por el adaptador real, sin cambiar su código.
- **SC-006**: Un donante publica una donación de un lote y la ve en el catálogo en una sola
  operación, con o sin CUM disponible.
- **SC-007**: Objetivos de NFR-DON-01 (catálogo P95 ≤ 500 ms / P99 ≤ 1 000 ms a 15 RPS; compromiso
  P95 ≤ 100 ms / P99 ≤ 250 ms a 20 RPS) y NFR-DON-02; si se miden, se reporta como medición de
  laboratorio con su entorno.
- **SC-008**: Cada escenario ESC-DON de los relatos incluidos tiene una prueba automática que pasa y
  conserva su etiqueta `@RF-DON-…`.
- **SC-009**: En las pruebas de alertas, 0 lotes con más de una alerta o más de un recordatorio, y 0
  alertas para lotes de tipo `estimada`, con 0 disponibles o no elegibles.
- **SC-010**: El 100 % de los lotes que cumplen la condición de alerta o de recordatorio tiene su
  aviso en la bandeja menos de 2 horas después, incluso si una revisión horaria falla.

## Supuestos

- **Alcance E2** (`docs/plan/plan-entrega-2.md`, "Alcance del prototipo"): RF-DON-01 a 05 y la
  parte de RF-DON-06 que no usa correo (historias 5 y 6). La historia 6 se intenta después de la 5:
  si no alcanza el tiempo, queda documentada como pendiente.
- **Pendiente si alcanza el tiempo: correo** (RF-DON-06, `domain.md` §5.1). Incluye el correo de
  ESC-DON-23 y 26, el resumen diario de las 07:00 a los administradores (ESC-DON-28) y los 3
  reintentos ante falla del servidor (ESC-DON-29). Hoy no hay servidor de correo en el entorno
  (`docker-compose.yml`, `.env.example`), y agregarlo toca archivos compartidos (PR). En E2 las
  pruebas de ESC-DON-23 y 26 verifican solo la parte de la plataforma.
- **Futuro: cierre y vencimiento** (RF-DON-07, T5, T6, T11; ESC-DON-30 a 32) y, con ellos, el aviso
  de cierre (ESC-DON-27). En E2 ningún proceso pasa lotes a `Cerrado` ni `Vencido`, no se emiten
  `LoteCerrado` ni `LoteVencido` y lo que sobra al vencer no pasa a no aprovechada (I-LOT-14). La
  elegibilidad por la hora (FR-005) basta para que esos lotes no se comprometan ni aparezcan en el
  catálogo, y la liberación de un lote no vigente ya envía la cantidad a no aprovechada (FR-008).
- **Futuro: retiro de un lote** (RF-DON-08, `Posterior`; T7; ESC-DON-33 y 43). Se mantiene lo
  acordado con Jose: rechazar el retiro mientras haya asignaciones `Comprometida`.
- **Futuro: extensión del plazo** (RF-DON-09, `Posterior`; T9, T10; ESC-DON-34 y 35). Necesita
  `PlazoExtendido` en el catálogo de eventos y resolver el `[PENDIENTE]` de I-LOT-8; mientras
  tanto rige PL-DON-09 (un lote `Cerrado` solo pasa a `Vencido`).
- Publicación lote por lote (RF-DON-01, T1): en una donación se publican los lotes válidos y los
  inválidos quedan en `Borrador` con su motivo. Editar, volver a publicar o eliminar un lote en
  `Borrador` es `Posterior` (`domain.md` §3.1 y §3.4), así que en E2 ese lote queda guardado sin
  salir al catálogo, el donante lo ve con su motivo en sus lotes (FR-019) y corrige enviándolo en
  una donación nueva.
- La autorización de IAM (FR-002) se evalúa para toda la donación: si se niega, no se crea nada.
- La publicación exige la cabecera `Idempotency-Key`, como las operaciones de RES (ADR-005): un
  reintento con la misma clave y el mismo contenido devuelve la donación original y, con otro
  contenido, se rechaza como conflicto; así un reintento tras un 503 no duplica la donación
  (decisión de Kelly en `/speckit-plan`, PL-DON-19).
- La habilitación del donante la da el puerto de autorización de IAM con la acción `PUBLICAR` (en E2,
  su *fake* hasta la integración); la titularidad de la organización la decide IAM.
- Unidades admitidas en E2: `unidad`, `kg`, `litro` y `paquete` (`domain.md` §3.1, ya actualizado).
  Las cantidades son decimales > 0.
- El rechazo por reutilizar una clave con otro contenido requiere un código nuevo en el contrato
  `GestionInventario` y su *fake*; se propone por PR a `shared/` revisado por Jose (constitución,
  principio IV). Igual para el puerto `CatalogoCategorias`.
- DON solo tiene los paquetes vacíos que dejó la Fase 0: no hay código previo que marcar como
  especificación posterior al código.
- Caída de PostgreSQL, 503 y reintentos del *outbox*: los resuelve la Fase 0 (ADR-005).

## Aclaraciones

### Sesión 2026-12-06

- P: ¿Qué parte de las alertas (RF-DON-06) entra en E2? → R: La alerta al publicar, la bandeja de
  avisos, la revisión horaria (alerta al cruzar el umbral) y el recordatorio de 24 horas. El correo
  queda pendiente: se hace si alcanza el tiempo.
- P: ¿Se construye el cierre y vencimiento de lotes (RF-DON-07)? → R: No en E2; queda documentado
  como futuro y la elegibilidad por la hora protege el catálogo y el compromiso.
- P: ¿Entran el retiro (RF-DON-08) o la extensión del plazo (RF-DON-09)? → R: No; los dos quedan
  documentados como futuro (`Posterior` en E1).
- P: Si en una donación unos lotes cumplen las invariantes y otros no, ¿qué se publica? → R: Los
  válidos; los inválidos quedan en `Borrador` con su motivo, como dice T1 para cada lote (opción B).
- P: Si la ventana de recogida termina después del plazo de aprovechamiento, ¿se rechaza el lote o
  se publica igual? → R: Se rechaza (I-LOT-4, opción A): el fin de la ventana no puede superar el
  plazo; no se recorta (I-LOT-4 y ESC-DON-44 en E1). Falta informarlo a Jose (P-DON-05, punto 2);
  RES ya limita la reserva al menor de los dos, así que no cambia.
- P: ¿Quién puede consultar el catálogo de lotes disponibles? → R: Cualquier usuario autenticado
  (opción B): receptora, donante o administrador. Reservar sigue exigiendo la autorización
  `RESERVAR` de IAM, que valida RES. Se actualizó RF-DON-05 de E1, que decía «receptoras y
  administradores».
- P: ¿Qué significa en el catálogo el filtro «por disponibilidad»? → R: Una cantidad mínima de
  unidades disponibles (opción A): solo se muestran los lotes cuyo disponible la alcanza.
- P: ¿La unidad de un lote se elige de una lista cerrada o el donante la escribe libremente? → R:
  Lista cerrada (opción A): `unidad`, `kg`, `litro` y `paquete`; cualquier otra se rechaza.
- P: ¿El donante tiene en E2 una consulta de «mis lotes», con el estado, el disponible y el motivo
  de los que quedaron en `Borrador`? → R: Sí (opción A): solo lectura y solo los lotes de su
  organización (FR-019, RF-DON-10 nuevo en E1).
