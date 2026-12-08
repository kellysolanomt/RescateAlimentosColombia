# Requisitos — Donaciones e inventario (`DON`)

Responsable: **Kelly** · Revisor: **Jose** · Estado: borrador para revisión (29-nov-2026)

Generado con el prompt PL-DON-04 (`prompt-logbook.md`). Modelo de dominio: `domain.md`, que es la única fuente de contenido. Escenarios: `scenarios.feature`; cada uno lleva la etiqueta de su requisito y un ID estable `@ESC-DON-NN`. Trazabilidad: `traceability.csv`.

## Resumen

| ID | Requisito | Prioridad | Reglas | Escenarios |
|---|---|---|---|---|
| RF-DON-01 | Publicar un lote | MVP | RN-03, RN-05, RN-09, RN-12 | ESC-DON-01 a 07, 44, 45, 48, 49, 53 |
| RF-DON-02 | Comprometer inventario para una reserva | MVP | RN-02, RN-05, RN-07, RN-08 | ESC-DON-08 a 13, 54 |
| RF-DON-03 | Liberar inventario de una reserva cancelada o expirada | MVP | RN-04, RN-07, RN-08 | ESC-DON-14 a 17 |
| RF-DON-04 | Consumir inventario al registrar una recogida | MVP | RN-07, RN-08 | ESC-DON-18 a 20, 41, 42 |
| RF-DON-05 | Consultar el catálogo con filtros y prioridad por fecha límite | MVP | RN-05, RN-10 | ESC-DON-21, 22, 46, 50, 51 |
| RF-DON-06 | Alertar y avisar sobre lotes próximos a vencer o cerrados | MVP | RN-07, RN-08, RN-10 | ESC-DON-23 a 29 |
| RF-DON-07 | Cerrar y vencer lotes | MVP | RN-03, RN-05, RN-08 | ESC-DON-30 a 32 |
| RF-DON-08 | Retirar un lote | Posterior | RN-08 | ESC-DON-33, 43 |
| RF-DON-09 | Extender el plazo de aprovechamiento | Posterior | RN-03, RN-05 | ESC-DON-34, 35 |
| RF-DON-10 | Consultar los lotes propios | MVP | — | ESC-DON-47 |
| RF-DON-11 | Exponer las categorías admitidas a CUM | MVP | — | ESC-DON-52 |
| NFR-DON-01 | Desempeño del catálogo y del compromiso de inventario | MVP | RN-02 | ESC-DON-36, 37 |
| NFR-DON-02 | Disponibilidad y tolerancia a fallos del inventario y las notificaciones | MVP | RN-02, RN-07, RN-08 | ESC-DON-38, 39, 40 |

## Requisitos funcionales

### RF-DON-01 — Publicar un lote

- **Enunciado:** el donante debe poder publicar un lote en `Borrador` (T1). El sistema lo pasa a `Publicado` solo si se cumplen todas estas condiciones:
  - la fecha límite no ha pasado, sea cual sea su tipo (I-LOT-1);
  - la categoría es una de las admitidas, CAT-01 a CAT-06 (I-LOT-2);
  - el plazo de aprovechamiento es posterior a la hora de publicación y no supera la fecha límite (I-LOT-3);
  - la ventana de recogida es válida: empieza antes de terminar y su fin no supera el plazo de aprovechamiento; si no, se rechaza sin recortarla (I-LOT-4);
  - la unidad es una de las admitidas: `unidad`, `kg`, `litro` o `paquete` (`domain.md` §3.1);
  - el donante aceptó la declaración de aptitud para consumo humano (I-LOT-11).

  Si alguna falla, el lote sigue en `Borrador` con el motivo del rechazo. La publicación no depende de la prevalidación de CUM (I-LOT-12).
- **Justificación:** RN-03 es la invariante de producto que impide donar alimentos vencidos o de categorías no admitidas. Lo que declara el donante no es una certificación (RN-12, Ley 1990 art. 18). La exigencia de la declaración de aptitud se apoya en una regla candidata (RN-13, PL-DON-01) que no se etiqueta hasta que el equipo la agregue a `propuesta.md` §7.
- **Reglas:** RN-03, RN-05, RN-09, RN-12.
- **Prioridad:** MVP.
- **Criterios de aceptación:** ESC-DON-01 a ESC-DON-07, ESC-DON-44, ESC-DON-45, ESC-DON-48, ESC-DON-49 y ESC-DON-53.

### RF-DON-02 — Comprometer inventario para una reserva

- **Enunciado:** por el puerto `GestionInventario`, RES debe poder comprometer una cantidad de un lote para una reserva (T2, T3). La operación se ejecuta dentro de la transacción de RES y bloquea la fila del lote. Solo se acepta si:
  - el lote es elegible según la hora del momento, sin confiar en el estado guardado (§3.4);
  - la cantidad pedida no supera la disponible (I-LOT-5).

  Devuelve una asignación con referencia estable, cantidad y unidad. Si deja el disponible en 0, el lote pasa a `Agotado`. La misma clave de idempotencia para la misma reserva, con el mismo lote y la misma cantidad, devuelve la misma asignación; con otro lote u otra cantidad se rechaza. La misma clave con otra reserva crea una asignación distinta (I-LOT-7).
- **Justificación:** RN-02 exige que ninguna reserva supere el inventario, ni siquiera con solicitudes concurrentes (caso borde 1).
- **Reglas:** RN-02, RN-05, RN-07, RN-08.
- **Prioridad:** MVP.
- **Criterios de aceptación:** ESC-DON-08 a ESC-DON-13 y ESC-DON-54.

### RF-DON-03 — Liberar inventario de una reserva cancelada o expirada

- **Enunciado:** RES debe poder liberar una asignación `Comprometida`. La cantidad va a un lugar distinto según el estado del lote (I-LOT-8):
  - **vigente** (`Publicado` o `Agotado` con plazo y fecha vigentes): vuelve al disponible, y si el lote estaba `Agotado` pasa a `Publicado` (T4);
  - **`Cerrado`, `Vencido` o `Retirado`:** pasa a `cantidadNoAprovechada` (T8, T12), porque en el MVP esas unidades ya no pueden entregarse.

  Liberar de nuevo una asignación que ya no está `Comprometida` se rechaza como conflicto y no devuelve la cantidad dos veces (I-LOT-7).
- **Justificación:** RN-04 pide que una reserva expirada libere inventario solo si el lote sigue siendo elegible. Un lote `Agotado` y vigente recupera la elegibilidad al volver a `Publicado`.
- **Reglas:** RN-04, RN-07, RN-08.
- **Prioridad:** MVP.
- **Criterios de aceptación:** ESC-DON-14 a ESC-DON-17.

### RF-DON-04 — Consumir inventario al registrar una recogida

- **Enunciado:** RES debe poder consumir una asignación `Comprometida` de un lote **vigente**, sea `Publicado` o `Agotado`, indicando la cantidad entregada, que no puede superar la comprometida (I-LOT-9). Un lote `Agotado` porque una reserva tomó todo el saldo sigue admitiendo la recogida de esa reserva mientras esté vigente y dentro de su ventana, algo que valida RES. La asignación pasa a `Consumida` y se cierra por la cantidad comprometida completa. Si la entrega es parcial, la diferencia se registra en `cantidadFaltante` del lote y **no vuelve al disponible**. El evento `InventarioConsumido` lleva la cantidad entregada y la faltante. Consumir una asignación ya liberada, o liberar una ya consumida, se rechaza como conflicto: solo una de las dos transiciones es efectiva (caso borde 5). El registro de la recogida en RES y el cierre de la asignación en DON van en la misma transacción: si cualquiera de los dos falla, se revierte la operación completa y la asignación sigue `Comprometida`.
- **Justificación:** el inventario debe reflejar lo que efectivamente salió del lote. Una transición repetida o contradictoria no debe mover el inventario dos veces (RN-07). Si el donante no tenía las unidades, devolverlas al catálogo ofrecería alimento que no existe; por eso se registran como faltantes, aparte de lo no aprovechado (decisión de Kelly y Jose, 30-nov).
- **Reglas:** RN-07, RN-08.
- **Prioridad:** MVP.
- **Criterios de aceptación:** ESC-DON-18 a ESC-DON-20, ESC-DON-41 y ESC-DON-42.

### RF-DON-05 — Consultar el catálogo con filtros y prioridad por fecha límite

- **Enunciado:** cualquier usuario autenticado (receptora, donante o administrador) debe poder consultar los lotes elegibles con cantidad disponible mayor que 0, filtrando por municipio del punto de recogida, por categoría y por disponibilidad, entendida como una cantidad mínima de unidades disponibles. Reservar sigue exigiendo una receptora autorizada por IAM (RN-01), algo que valida RES. El resultado se ordena por la fecha límite más próxima, sin importar su tipo (I-LOT-10, «priorizar»). No se muestran lotes `Agotado`, `Cerrado`, `Vencido`, `Retirado` ni `Borrador`.
- **Justificación:** el catálogo es el punto de entrada de la reserva (`propuesta.md` §5), y priorizar por fecha límite ayuda a rescatar primero lo que vence antes (RN-10).
- **Reglas:** RN-05, RN-10.
- **Prioridad:** MVP.
- **Criterios de aceptación:** ESC-DON-21, ESC-DON-22, ESC-DON-46, ESC-DON-50 y ESC-DON-51.

### RF-DON-06 — Alertar y avisar sobre lotes próximos a vencer o cerrados

- **Enunciado:** el sistema debe enviar, según la política de `domain.md` §5.1:
  - **la alerta de RN-10**, una vez por lote, al donante y a los administradores, cuando a un lote de tipo `vencimiento` o `duracionMinima` le faltan menos de 5 días para su fecha límite y sigue con cantidad disponible. Se envía al publicarlo o cuando un proceso que corre cada hora detecta que cruzó el umbral. No aplica al tipo `estimada`;
  - **el recordatorio final**, una vez por lote, 24 horas antes de la fecha límite;
  - **el aviso de cierre**, una vez por cierre y para cualquier tipo de fecha, cuando el lote pasa a `Cerrado` con unidades sin entregar;
  - **el resumen diario** a los administradores, a las 07:00 hora de Colombia.

  Los canales del MVP son la notificación en la plataforma y el correo. Si el correo falla, se reintenta hasta 3 veces y la notificación en la plataforma queda igual. Ninguna falla de notificación bloquea la publicación ni las reservas.
- **Justificación:** la Ley 1990 art. 8 num. 2 prefiere entregar cinco días antes del vencimiento (RN-10). Kelly decidió los destinatarios, los canales y la frecuencia (PL-DON-02).
- **Reglas:** RN-10, RN-07 (sin avisos duplicados), RN-08 (evento `AlertaVencimientoEmitida`).
- **Prioridad:** MVP.
- **Criterios de aceptación:** ESC-DON-23 a ESC-DON-29.

### RF-DON-07 — Cerrar y vencer lotes

- **Enunciado:** cuando se cumple el plazo de aprovechamiento de un lote `Publicado` o `Agotado` que aún tiene unidades sin consumir, el sistema lo pasa a `Cerrado` (T5). Cuando pasa la fecha límite, lo pasa a `Vencido` y la cantidad disponible restante va a `cantidadNoAprovechada` (T11, I-LOT-14). Un lote `Agotado` con todas sus unidades consumidas se queda en `Agotado` (T6). Cada cambio emite `LoteCerrado` o `LoteVencido`.
- **Justificación:** RN-03 impide comprometer alimentos vencidos, y RN-05 exige respetar los plazos definidos por el donante.
- **Reglas:** RN-03, RN-05, RN-08.
- **Prioridad:** MVP.
- **Criterios de aceptación:** ESC-DON-30 a ESC-DON-32.

### RF-DON-08 — Retirar un lote

- **Enunciado:** el donante titular debe poder retirar un lote `Publicado` que no tenga asignaciones `Comprometida` (T7). El lote pasa a `Retirado` y su cantidad disponible va a `cantidadNoAprovechada` (I-LOT-14).
- **Justificación:** el donante puede dejar de tener el excedente; la operación queda auditada (RN-08).
- **Reglas:** RN-08.
- **Prioridad:** Posterior (decisión de Kelly, 29-nov). En el MVP ningún lote llega a `Retirado`. Si al donante ya no le queda el excedente, el lote se cierra al cumplirse su plazo.
- **Criterios de aceptación:** ESC-DON-33 y ESC-DON-43.
- **Retiro con reservas activas:** si el lote tiene asignaciones `Comprometida`, el retiro se rechaza y el lote no cambia. Se permite cuando ya no queda ninguna (acordado con Jose el 30-nov; caso borde 6).

### RF-DON-09 — Extender el plazo de aprovechamiento

- **Enunciado:** el donante titular debe poder extender el plazo de un lote `Publicado`, `Agotado` o `Cerrado` (T9, T10). El plazo nuevo debe ser posterior a la hora actual y no superar la fecha límite, y debe venir con una ventana de recogida nueva. Un lote `Cerrado` vuelve a `Publicado`. Las reservas ya expiradas no se reactivan.
- **Justificación:** el donante puede aceptar recogidas después del plazo original (decisión de Kelly, PL-DON-03).
- **Reglas:** RN-03, RN-05.
- **Prioridad:** Posterior (decisión de Kelly).
- **Criterios de aceptación:** ESC-DON-34, ESC-DON-35.

### RF-DON-10 — Consultar los lotes propios

- **Enunciado:** el donante debe poder consultar los lotes de su organización en todos los estados, con la cantidad total, disponible, comprometida, entregada, faltante y no aprovechada, y el motivo de rechazo de los que siguen en `Borrador`. No ve lotes de otras organizaciones. Es una consulta de solo lectura: editar o eliminar un `Borrador` sigue siendo `Posterior`.
- **Justificación:** con la publicación lote por lote, un lote rechazado queda en `Borrador` y no aparece en el catálogo; el donante necesita ver su motivo y el efecto de las reservas sobre su inventario (I-LOT-5).
- **Reglas:** ninguna RN directa; protege la titularidad del donante (I-DON-2).
- **Prioridad:** MVP (decisión de Kelly, 6-dic, PL-DON-17).
- **Criterios de aceptación:** ESC-DON-47.

### RF-DON-11 — Exponer las categorías admitidas a CUM

- **Enunciado:** por el puerto `CatalogoCategorias` (`domain.md` §5), CUM debe poder consultar en solo lectura las categorías admitidas, CAT-01 a CAT-06 (`domain.md` §3.3), cada una con su código, su nombre y si requiere cadena de frío. En el piloto ninguna la requiere. El puerto no permite crear, modificar ni eliminar categorías.
- **Justificación:** CUM usa las categorías en su regla R-PRE-2 de prevalidación. Consultarlas a DON evita que CUM mantenga una copia que se aparte de la lista con la que DON valida la publicación (I-LOT-2).
- **Reglas:** ninguna RN directa; comparte con CUM la lista con la que DON aplica I-LOT-2 al publicar.
- **Prioridad:** MVP (decisión de Kelly, 6-dic, PL-DON-17).
- **Criterios de aceptación:** ESC-DON-52.

## Requisitos no funcionales

**Supuestos de carga y entorno** (objetivos, no mediciones):

- **Entorno:** el mismo de `NFR-RES-01`, porque el compromiso de inventario corre dentro de la transacción de la reserva. Docker Compose con FastAPI y PostgreSQL; API con 2 vCPU y 2 GiB, base de datos con 2 vCPU y 2 GiB.
- **Medición:** desde el cliente por HTTP, tras 60 s de calentamiento, durante 10 min.
- **Datos del piloto:** 2 000 lotes publicados en 3 municipios.
- `[PENDIENTE: equipo]` RES y CUM usan entornos distintos (CUM: una máquina de 4 vCPU y 8 GB, 15 min de prueba). El equipo debe acordar un entorno común para todos los NFR.

### NFR-DON-01 — Desempeño del catálogo y del compromiso de inventario

| Métrica | Objetivo |
|---|---|
| Consulta del catálogo con filtros (página de 20 lotes) | P95 ≤ 500 ms · P99 ≤ 1 000 ms con 15 RPS sostenidos. Se estima que las 60 receptoras del piloto, consultando a la vez cada 5 s, generan unas 12 RPS; se deja un margen pequeño |
| `comprometer` dentro de la transacción de RES, medido como tramo instrumentado | P95 ≤ 100 ms · P99 ≤ 250 ms, para que quepa dentro del objetivo de la reserva completa (P95 ≤ 300 ms, P99 ≤ 600 ms; NFR-RES-01). Carga: 20 RPS como meta de la prueba de carga, el mismo valor de NFR-RES-01, porque RES y DON participan en la misma operación (acordado con Jose el 30-nov). Si se ajusta, se cambia en los dos contextos a la vez |
| Contención | 20 % de los compromisos sobre los mismos 10 lotes, sin compromisos que superen el disponible |
| Errores | < 0,5 % de respuestas inesperadas |

- **Reglas:** RN-02. **Prioridad:** MVP. **Criterios:** ESC-DON-36, ESC-DON-37.

### NFR-DON-02 — Disponibilidad y tolerancia a fallos del inventario y las notificaciones

| Métrica | Objetivo |
|---|---|
| Disponibilidad del catálogo | ≥ 99,5 % mensual, medida con una sonda HTTP por minuto. Se cuentan como fallidas las sondas ausentes o con respuesta inesperada |
| Caída de PostgreSQL | Responder 503 en ≤ 2 s durante la caída y recuperar el servicio en ≤ 60 s desde que vuelve la base, sin compromisos duplicados (igual que NFR-RES-02) |
| Caída del servidor de correo | La publicación, las reservas y la notificación en la plataforma siguen funcionando. Se hacen 3 reintentos a los 1, 5 y 15 min |
| Falla del proceso de alertas | La siguiente ejecución, como máximo 60 min después, envía las alertas pendientes sin duplicar ninguna. Ninguna alerta llega más de 2 h tarde respecto al cruce del umbral |

- **Reglas:** RN-02, RN-07, RN-08. **Prioridad:** MVP. **Criterios:** ESC-DON-38 a ESC-DON-40.

## Escenarios pendientes de decisión

No se escribieron escenarios para estos casos porque el comportamiento aún no está decidido:

| Caso | Pendiente |
|---|---|
| ~~Criterio con que IAM habilita a un donante para publicar~~. Resuelto el 7-dic: organización `Verificada` con membresía activa de perfil Donante (IAM, acción `PUBLICAR`). La negativa ya tiene escenario (ESC-DON-49) y el criterio lo prueban los escenarios de IAM (ESC-IAM-11 y 29) | P-DON-01 (resuelto) |
| Rótulo con solo mes y año; hora de corte de la fecha límite | Supuestos F de PL-DON-02 (equipo) |
