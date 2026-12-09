# Sesión de DON: /speckit-specify y /speckit-clarify

## Usuario (2026-12-07 01:19 UTC)

> [Texto pegado]
>
> /speckit-specify
> SPECIFY_FEATURE_DIRECTORY=specs/002-donations-inventory
>
> Donaciones e inventario (DON) para la Entrega 2, en español. Sigue la constitución
> (.specify/memory/constitution.md) y usa como modelo de formato
> specs/004-compliance-traceability/spec.md de la rama origin/feature/compliance-traceability-e2.
>
> Fuente de verdad del dominio: docs/specs/donations-inventory/ (domain.md, requirements.md,
> scenarios.feature). Referencia por ID (RF-DON-NN, NFR-DON-NN, RN-NN, ESC-DON-NN, I-LOT-NN,
> T1–T12) en vez de copiar; si algo contradice esos archivos, mandan ellos.
>
> Alcance E2 según docs/plan/plan-entrega-2.md (tabla "Alcance del prototipo"):
> - publicar una donación con lotes (RF-DON-01);
> - catálogo con filtros y prioridad por fecha límite (RF-DON-05);
> - el adaptador real del puerto GestionInventario de shared/contratos/inventario.py
>   (comprometer, liberar, consumir; RF-DON-02, 03 y 04), con bloqueo de fila, idempotencia
>   de comprometer por clave y los eventos del catálogo en la misma transacción, porque RES
>   ya lo consume en develop.
>
> Hechos ya decididos que la spec debe respetar:
> - DON no llama a CUM al publicar: el donante pide la prevalidación a CUM por HTTP antes
>   de publicar, y DON publica con sus invariantes aunque CUM no responda (I-LOT-12, RN-09).
> - CUM necesita las categorías admitidas (R-PRE-2): considera exponer CatalogoCategorias
>   como puerto de solo lectura (domain.md §5).
> - Errores y semántica del contrato GestionInventario, incluida la alineación de PL-DON-09
>   (T8 a no aprovechada; repetir liberar o consumir es conflicto).
>
> No decidas el alcance de RF-DON-06 (alertas), RF-DON-07 (cierre y vencimiento),
> RF-DON-08 (retiro) ni RF-DON-09 (extender plazo, Posterior): plantéalos como preguntas de
> aclaración. No incluyas detalles de implementación (tablas, rutas HTTP, librerías): eso va
> en /speckit-plan.
>
> [Fin del texto pegado]

## Claude

Sigo reuniendo las fuentes (contratos, el *fake* y la autorización) antes de escribir el borrador de la spec en el plan.

Ya tengo las fuentes. Escribo el plan con el borrador completo de la spec.

The template matches the core one. Now I'll write the spec, the checklist, and `feature.json`.

All cited IDs exist in the E1 sources. Now the checklist.

I wrote the DON spec for Entrega 2. Three scope questions are left open on purpose, as you asked, so it isn't ready for `/speckit-plan` until you answer them.

- **`SPECIFY_FEATURE_DIRECTORY`**: `specs/002-donations-inventory`
- **`SPEC_FILE`**: `specs/002-donations-inventory/spec.md`
- **Also created**: `checklists/requirements.md` and `.specify/feature.json`. There are no extension hooks, and nothing is committed.
- **Checklist**: everything passes except "no [NEEDS CLARIFICATION] markers remain". The only markers are the three questions below.
- **IDs**: every RF, ESC, I-LOT and P-DON ID the spec cites exists in `docs/specs/donations-inventory/`.

**What the spec covers:** four user stories.
1. The real `GestionInventario` adapter (comprometer, liberar, consumir) for RES. It follows the PL-DON-09 alignment: a lot in T8 goes to "no aprovechada", and repeating liberar or consumir returns `asignacion_no_comprometida`.
2. Publishing a donation with its lots. Publishing never calls or waits for CUM (I-LOT-12).
3. The catalog with filters and priority by deadline, with eligibility checked against the current time.
4. `CatalogoCategorias` as a read-only port for CUM.

**Things you should check:**
- **The shared fake doesn't match ESC-DON-13.** `InventarioFake.comprometer` (`src/rescate/shared/fakes.py:221`) returns the original assignment when the key and reservation match, without comparing the quantity. With the same key and a different reservation, it creates a new assignment. The E1 spec takes precedence, so the real adapter must reject both cases as a conflict. That needs a new error code, which goes to `shared/` through a PR reviewed by Jose. I wrote it down as a dependency.
- **I added a default you didn't ask for:** a donation publishes all or nothing. If any lot fails, none are published and each lot gets its reason. It's in Assumptions; confirm it or change it.
- `CatalogoCategorias` doesn't exist in `shared/contratos/` yet either, so it also needs a PR to `shared/`.

## Question 1: Alerts (RF-DON-06)

**Context**: "FR-014 (RF-DON-06): Alertas y avisos de RN-10."

**What we need to know**: How much of RF-DON-06 goes into E2?

| Option | Answer | Implications |
|--------|--------|--------------|
| A | Only the alert when publishing, emitted as the `AlertaVencimientoEmitida` event | ESC-DON-23 gets covered. No email and no hourly job. |
| B | The full alert policy in `domain.md` §5.1 (platform and email, hourly job, final reminder, daily summary) | Covers ESC-DON-23 to 29, but adds a lot of work for Monday. |
| C | Out of E2 | RF-DON-06 is an MVP requirement with no test in E2. |
| Custom | Your own answer | — |

## Question 2: Closing and expiry (RF-DON-07)

**Context**: "FR-015 (RF-DON-07): Cierre y vencimiento de lotes (T5, T6, T11)."

**What we need to know**: Do we build the job that moves lots to `Cerrado` and `Vencido`?

| Option | Answer | Implications |
|--------|--------|--------------|
| A | No. Checking eligibility against the current time (FR-005) is enough for E2 | Lots can't be reserved or shown in the catalog after their deadline, but `LoteCerrado` and `LoteVencido` are never emitted. |
| B | Yes, the hourly job with both events | Covers ESC-DON-30 to 32, and CUM can audit closures. |
| C | Only the deadline expiry (T11) | Moves unused units to "no aprovechada" but skips closing. |
| Custom | Your own answer | — |

## Question 3: Withdrawal and deadline extension (RF-DON-08, RF-DON-09)

**Context**: "FR-016 (RF-DON-08, RF-DON-09, ambos `Posterior`)."

**What we need to know**: Do both stay out of E2?

| Option | Answer | Implications |
|--------|--------|--------------|
| A | Both stay out, since they're `Posterior` | Matches E1 and the scope of the prototype. |
| B | Include only withdrawal (T7) | Adds `LoteRetirado` and ESC-DON-33 and 43. |
| C | Include both | Extending the deadline reopens the I-LOT-8 `[PENDIENTE]`. |
| Custom | Your own answer | — |

Reply like "Q1: A, Q2: A, Q3: A" and I'll replace the markers, re-check the spec and leave it ready for `/speckit-plan`. Remember to log this iteration as the next `PL-DON-NN` entry in your context's logbook.

**Herramientas usadas:**

- `Skill`: speckit-specify
- `PowerShell`: Check hooks, specs dirs and model spec
- `PowerShell`: Read spec template and constitution
- `Read`: docs\specs\donations-inventory\domain.md
- `Read`: docs\specs\donations-inventory\requirements.md
- `PowerShell`: Read scenarios IDs and shared contracts
- `Grep`: Alcance del prototipo|DON|CatalogoCategorias|prueba de punta a punta
- `Grep`: PL-DON-09
- `PowerShell`: Inspect DON code, fakes, authorization and frontier doc
- `Read`: src\rescate\shared\fakes.py
- `Grep`: ESC-DON-1[23]|ESC-DON-07|ESC-DON-2[12]
- `Write`: [REDACTADO]\.claude\plans\pasted-content-id-0fc1-speckit-specify-mossy-dewdrop.md
- `ExitPlanMode`
- `Bash`: Resolve the spec template
- `Bash`: Write spec.md from approved plan and feature.json
- `Edit`: specs\002-donations-inventory\spec.md
- `Bash`: Verify every cited ID exists in E1 sources
- `Write`: specs\002-donations-inventory\checklists\requirements.md

## Usuario (2026-12-07 01:35 UTC)

> debe quedar en español

## Claude

Listo, la spec y la lista de verificación ya están completamente en español.

- **`spec.md`:** traduje los encabezados de la plantilla. Quedaron así: «Escenarios de usuario y pruebas», «Historia de usuario N (Prioridad: PN)», «Por qué esta prioridad», «Prueba independiente», «Escenarios de aceptación», «Casos borde», «Requisitos funcionales», «Entidades clave», «Criterios de éxito», «Resultados medibles» y «Supuestos». Los escenarios usan **Dado / Cuando / Entonces**, y los marcadores pendientes ahora dicen `[NECESITA ACLARACIÓN: …]`. También corregí la concordancia en tres frases: «Dado un lote con 40 disponibles», «Dado que CUM no responde» y «Dadas las categorías».
- **`checklists/requirements.md`:** traducida entera, con el mismo resultado de antes. Todo pasa salvo «No quedan marcadores [NECESITA ACLARACIÓN]».

El contenido no cambió: siguen siendo los mismos FR, SC, IDs y supuestos. Los comandos siguientes de Spec Kit leen la spec sin depender de los encabezados en inglés.

Las tres preguntas siguen pendientes:

| Pregunta | Tema | A | B | C |
|---|---|---|---|---|
| P1 | Alertas (RF-DON-06) | Solo la alerta al publicar (`AlertaVencimientoEmitida`) | Toda la política de §5.1 (plataforma, correo, proceso cada hora, recordatorio, resumen diario) | Fuera de E2 |
| P2 | Cierre y vencimiento (RF-DON-07) | No se construye: basta con que la elegibilidad por la hora (FR-005) impida comprometer y ofrecer esos lotes | Proceso cada hora con `LoteCerrado` y `LoteVencido` | Solo el vencimiento (T11) |
| P3 | Retiro y extensión del plazo (RF-DON-08/09) | Los dos fuera (`Posterior`) | Solo el retiro (T7) | Los dos |

Responde, por ejemplo, «P1: A, P2: A, P3: A». Con eso reemplazo los marcadores, reviso la spec y la dejo lista para `/speckit-plan`. Falta que confirmes o cambies un supuesto que agregué sin que lo pidieras: la publicación es de todo o nada por donación (si un lote no cumple, no se publica ninguno).

**Herramientas usadas:**

- `Bash`: Translate spec headings and keywords to Spanish
- `Bash`: Fix Spanish grammar in Dado clauses
- `Write`: specs\002-donations-inventory\checklists\requirements.md

## Usuario (2026-12-07 01:42 UTC)

> repiteme el porqué de cada pregunta

## Claude

Cada pregunta es una decisión de alcance que la constitución y tu encargo me piden no tomar por mi cuenta: «No decidas el alcance de RF-DON-06, 07, 08 ni 09».

**P1 — Alertas (RF-DON-06)**
- **Hay tensión entre E1 y el plan de E2.** En E1, RF-DON-06 es `MVP`, pero la tabla «Alcance del prototipo» de E2 para DON solo nombra publicar, el catálogo y el compromiso de inventario; no menciona alertas.
- **La política completa de `domain.md` §5.1 es grande.** Incluye la bandeja en la plataforma, el correo con 3 reintentos, un proceso cada hora, el recordatorio de 24 h, el aviso de cierre y el resumen diario a las 07:00. Son 7 escenarios (ESC-DON-23 a 29) y un servidor de correo que hoy no existe.
- **Hay un punto intermedio barato.** Al publicar, emitir solo `AlertaVencimientoEmitida` (que ya está en el catálogo de eventos v1) cubre ESC-DON-23 y deja la alerta auditada en CUM.
- **De la respuesta depende** si `/speckit-plan` necesita un adaptador de notificaciones y un proceso programado.

**P2 — Cierre y vencimiento (RF-DON-07)**
- **También es `MVP` en E1 y tampoco aparece en la tabla de E2.**
- **Ya hay una protección.** El dominio (§3.4) calcula la elegibilidad y la vigencia con la hora, sin confiar en el estado guardado. Por eso, aunque nadie pase los lotes a `Cerrado` o `Vencido`, no se pueden comprometer ni aparecen en el catálogo (ESC-DON-11).
- **Sin el proceso se pierde algo:**
  - no se emiten `LoteCerrado` ni `LoteVencido`, que CUM audita y RES escucha;
  - el estado guardado queda desactualizado;
  - las unidades sobrantes no pasan a `cantidadNoAprovechada` (T11, I-LOT-14), y eso afecta los indicadores de CUM.
- **De la respuesta depende** si DON necesita un proceso programado y cuáles de ESC-DON-30 a 32 entran en las pruebas.

**P3 — Retiro y extensión del plazo (RF-DON-08 y 09)**
- **Los dos son `Posterior` por decisión tuya en E1**, así que lo natural es dejarlos fuera. Aun así, no me corresponde confirmarlo.
- **El retiro (T7) es pequeño**, pero agrega `LoteRetirado`, que está en el catálogo, y la regla acordada con Jose de rechazarlo si hay reservas activas (ESC-DON-43).
- **La extensión (T9, T10) es más delicada.**
  - `PlazoExtendido` no está en el catálogo de eventos v1, así que incluirla exige un PR a `shared/`.
  - Reabre el `[PENDIENTE]` de I-LOT-8: si lo liberado de un lote `Cerrado` debe volver al disponible.
  - Contradice la alineación de PL-DON-09 («en el MVP un `Cerrado` solo pasa a `Vencido`»).
- **De la respuesta depende** si la spec mantiene esa alineación tal como está.

## Usuario (2026-12-07 02:24 UTC)

> A ver, en P1: la idea es seguir lo que se acordo en E2, sin embargo, que tan dificil es hace rlo que dice? tipo, el servidor de correos y eso. En P2, respecto al cierre que se decía en el plan? P3: misma pregunta

## Claude

Revisé el plan de E2, `ajustes-2026-11-29.md`, `plan-general.md`, `docker-compose.yml`, `.env.example` y el código de `develop` que ya tienes.

**Primero, qué dice el plan de E2 sobre los tres temas: nada.** La tabla «Alcance del prototipo» pide para DON solo «publicar donación con lotes, catálogo con filtros, compromiso atómico de inventario». No hay ninguna mención a alertas, correo, cierre, vencimiento, retiro ni extensión del plazo. La única pista es ADR-003, que dice que las «notificaciones» viajan por eventos con *outbox*. Seguir lo acordado en E2 significa entonces dejar fuera los tres, salvo lo que sea barato y aporte a la prueba de punta a punta.

## P1 — Alertas: ¿qué tan difícil es lo de E1?

| Pieza | Estado hoy | Esfuerzo |
|---|---|---|
| Alerta al publicar (evento `AlertaVencimientoEmitida`) | El evento ya está en el catálogo v1 y el *outbox* ya funciona | **Bajo**: unas líneas en el caso de uso de publicar |
| Proceso que corre cada hora | No existe en DON, pero RES ya tiene uno igual en su `composicion.py` (una tarea periódica para expirar reservas). Se copia el patrón sin tocar `main.py` | **Medio** |
| Bandeja de avisos en la plataforma | No existe: requiere tabla, consulta y endpoint | **Medio** |
| Correo | **No hay nada**: ni servidor en `docker-compose.yml`, ni variables SMTP en `.env.example`, ni dependencia en `pyproject.toml`. Habría que agregar un servicio de correo de prueba (tipo Mailpit) al *compose*, que es un archivo compartido y va por PR, más los 3 reintentos a 1, 5 y 15 min | **Alto** para el plazo del lunes |
| Recordatorio de 24 h y resumen diario de las 07:00 | Dependen de las dos piezas anteriores | **Medio** |

**Recomendación:** solo la alerta al publicar, como evento. Así CUM la audita y queda cubierto ESC-DON-23. El correo y la bandeja quedan como `Posterior` en E2.

## P2 — Cierre y vencimiento: ¿qué decía el plan?

El plan no dice nada, y no hace falta para que el flujo funcione. Los lotes cerrados o vencidos no se pueden reservar ni aparecen en el catálogo, porque la elegibilidad se calcula con la hora (ESC-DON-11). El *fake* actual de la Fase 0 ya lo hace así: no cierra lotes y valida con `ahora < plazo_aprovechamiento`.

Si se quiere construir, el esfuerzo es **medio-bajo**:
- La tarea periódica sigue el mismo patrón de RES.
- Recorre los lotes con plazo o fecha límite cumplidos y aplica T5, T6 y T11.
- Emite `LoteCerrado` y `LoteVencido`, que ya están en el catálogo.
- Mueve las unidades sobrantes a no aprovechada.

Hoy nadie consume esos eventos en el código, salvo la auditoría de CUM, que audita lo que llegue.

**Recomendación:** fuera de E2. Basta con la elegibilidad por la hora (FR-005). Si al final sobra tiempo, es lo primero que conviene agregar, porque es barato y deja el estado guardado al día.

## P3 — Retiro y extensión: ¿qué decía el plan?

Tampoco aparecen. Además, los dos son `Posterior` por tu decisión en E1.

- **Retiro (T7):** esfuerzo **bajo**. Es un caso de uso, un endpoint y el evento `LoteRetirado`, que ya está en el catálogo. Pero no aporta a la prueba de punta a punta.
- **Extensión (T9, T10):** esfuerzo **medio** y con decisiones abiertas.
  - `PlazoExtendido` no está en el catálogo v1, así que necesita un PR a `shared/`.
  - Reabre el `[PENDIENTE]` de I-LOT-8.
  - Contradice la alineación de PL-DON-09.

**Recomendación:** los dos fuera.

En resumen, mi recomendación es **P1: A, P2: A, P3: A**. Si te sirve, lo aplico a la spec y dejo cada parte que queda fuera registrada en Supuestos con su motivo. Falta también tu respuesta sobre el supuesto de publicar todo o nada por donación.

**Herramientas usadas:**

- `Bash`: Search plans and infra for alerts, closing, email, schedulers
- `Bash`: Inspect outbox worker, RES expiry and lot event subscribers
- `Bash`: See how RES handles reservation expiry
- `Bash`: Check whether RES runs a periodic expiry job

## Usuario (2026-12-07 02:39 UTC)

> Entonces, hagamos la alerta al publicar, intentemos el proceso que corre cada hora y la bandeja de avisos. Tambien el recordatorio de 24h. El correo dejalo como pendiente. Si alcanza el tiempo se hace, si no no.No hagamos lo del cierre y vencimiento, pero si dejalo documentado como futuro. Tampoco lo de retiro, pero si documentalo

## Claude

Apliqué tus decisiones en `specs/002-donations-inventory/spec.md`. Ya no quedan marcadores `[NECESITA ACLARACIÓN]` y la lista de verificación pasa completa.

**Lo que se construye en E2 (dos historias nuevas):**
- **Historia 5 (P2): alerta al publicar y bandeja de avisos.**
  - Si un lote de tipo `vencimiento` o `duracionMinima` se publica con menos de 5 días para la fecha límite, el donante y los administradores reciben una alerta en la bandeja de la plataforma.
  - La alerta registra `AlertaVencimientoEmitida` y nunca bloquea la publicación.
  - El donante ve solo los avisos de sus lotes; el administrador ve los de todos.
  - Cubre la parte de plataforma de ESC-DON-23.
- **Historia 6 (P3): revisión cada hora.**
  - Alerta a los lotes que cruzan el umbral de 5 días y envía el recordatorio de 24 h, cada aviso una sola vez por lote.
  - Si una ejecución falla, la siguiente recupera lo pendiente sin duplicar, con un máximo de 2 h de retraso.
  - Cubre ESC-DON-24, 25, 26 (parte de plataforma) y 40.
  - Quedó como «se intenta después de la 5»: si no alcanza el tiempo, queda pendiente.
- **Requisitos y criterios:** FR-014 a FR-018 y SC-009 y SC-010. También agregué la entidad **Aviso** y casos borde: revisiones que se solapan, un lote que cruza los dos umbrales a la vez y uno que se agota y vuelve a publicarse.

**Lo que quedó documentado en Supuestos:**
- **Correo, pendiente si alcanza el tiempo.** Incluye el correo de ESC-DON-23 y 26, el resumen diario (ESC-DON-28) y los reintentos (ESC-DON-29). Anoté que hoy no hay servidor de correo y que agregarlo toca archivos compartidos.
- **Futuro: cierre y vencimiento** (RF-DON-07), con el aviso de cierre (ESC-DON-27). Dejé explicado qué se pierde sin ellos (`LoteCerrado` y `LoteVencido`, y el paso de lo sobrante a no aprovechada) y por qué el flujo sigue protegido: la elegibilidad se calcula con la hora.
- **Futuro: retiro** (RF-DON-08), manteniendo lo acordado con Jose, y **extensión del plazo** (RF-DON-09), con lo que exigiría.

Al final de la spec agregué una sección **«Aclaraciones — Sesión 2026-12-06»** con tus tres respuestas, igual que en la spec de CUM.

Sigue sin respuesta el supuesto de **publicar todo o nada por donación**: si un lote no cumple, no se publica ninguno. Confírmalo o cámbialo antes de `/speckit-plan`. Recuerda también registrar esta iteración como `PL-DON-NN` en tu bitácora; no he hecho commit.

**Herramientas usadas:**

- `Bash`: Read alert scenarios ESC-DON-23 to 29 and 40
- `Bash`: Show second half of the spec
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Bash`: Fix priority label, add clarifications section, verify
- `Bash`: Update checklist after clarifications

## Usuario (2026-12-07 02:43 UTC)

> Explicame eso del supuesto que falta

## Claude

Es una decisión que E1 no toma y que tomé yo por defecto, así que necesita tu confirmación.

**El vacío entre E1 y E2.** En E1, RF-DON-01 publica **un lote**: el lote está en `Borrador` y pasa a `Publicado` si cumple las invariantes; si no, «sigue en `Borrador` con el motivo» (T1). En E2, el plan pide **publicar una donación con lotes**, es decir, varios lotes en una sola operación. E1 no dice qué pasa si en esa operación unos lotes cumplen y otros no.

Por ejemplo, una panadería publica una donación con tres lotes:
- L1: pan tajado, válido.
- L2: galletas con la fecha límite ya pasada (incumple I-LOT-1).
- L3: tostadas, válido.

**Opción A: todo o nada (la que puse por defecto)**
- No se publica ninguno y el donante recibe el motivo de L2.
- Corrige L2 o lo quita, y vuelve a enviar la donación completa.
- **A favor:**
  - Es más simple: no hay donaciones a medias.
  - No hace falta guardar borradores, porque editar un `Borrador` es `Posterior` en E1.
- **En contra:** el donante repite el envío por un solo error.

**Opción B: se publican los válidos**
- L1 y L3 quedan `Publicado`; L2 queda en `Borrador` con su motivo, como dice T1 lote por lote.
- **A favor:** es lo más fiel a E1 y los lotes buenos llegan antes al catálogo.
- **En contra:**
  - L2 queda guardado en `Borrador` y alguien tiene que poder corregirlo y publicarlo después. Eso es editar un borrador, que es `Posterior`.
  - Si no se puede, L2 queda como basura.

**Opción C: se publican los válidos y los inválidos no se guardan**
- L1 y L3 se publican; de L2 solo se devuelve el motivo y el donante lo vuelve a enviar en otra donación.
- **A favor:** no deja borradores colgados.
- **En contra:**
  - La donación queda publicada solo con parte de lo que el donante envió.
  - Se separa un poco de T1, que dice que el lote «sigue en `Borrador`».

**Recomendación: A.** Es la más sencilla de construir y probar antes del lunes, no necesita la edición de borradores y no contradice E1, porque cada lote sigue validándose con las mismas invariantes. B es la más fiel al texto de E1, pero arrastra la edición de borradores, que es `Posterior`.

Dime A, B o C y lo dejo registrado en «Aclaraciones» y en Supuestos.

## Usuario (2026-12-07 02:46 UTC)

> la opcion B

## Claude

Listo: la spec ya usa la opción B, sin commit.

**Cambios en `specs/002-donations-inventory/spec.md`:**
- **FR-001:** cada lote se evalúa por separado. Pasa a `Publicado` si cumple y, si no, queda en `Borrador` con su motivo, sin frenar los demás lotes. La respuesta informa el estado y el motivo de cada lote.
- **Historia 2, escenario 8 (nuevo):** una donación de tres lotes donde el segundo tiene la fecha pasada. El primero y el tercero quedan publicados, cada uno con su `LotePublicado`; el segundo queda en `Borrador` y no aparece en el catálogo.
- **Casos borde:** el caso mixto, y el caso en que todos los lotes son inválidos: la donación queda guardada con todo en `Borrador`, sin eventos y sin nada en el catálogo.
- **Supuestos:** dos supuestos sobre la publicación.
  - Como editar, volver a publicar o eliminar un `Borrador` es `Posterior`, en E2 el lote inválido queda guardado sin salir al catálogo. El donante corrige enviándolo en una donación nueva.
  - La autorización de IAM se evalúa para toda la donación: si se niega, no se crea nada.
- **Aclaraciones:** quedó registrada la pregunta con tu respuesta.

Ten en cuenta que en E2 esos lotes en `Borrador` se quedan ahí sin uso: nadie puede corregirlos ni borrarlos hasta que exista la edición de borradores.

Con esto no queda nada abierto en la spec y puedes seguir con `/speckit-plan`. Falta registrar esta sesión como `PL-DON-NN` en tu bitácora; si quieres, la redacto.

**Herramientas usadas:**

- `Bash`: Locate lines to update for option B
- `Read`: specs\002-donations-inventory\spec.md
- `Read`: specs\002-donations-inventory\spec.md
- `Read`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md

## Usuario (2026-12-07 02:51 UTC)

> sí, redacta la entrada de la bitácora

## Claude

Agregué la entrada **PL-DON-15** al final de `docs/specs/donations-inventory/prompt-logbook.md`, con el mismo formato de las anteriores.

- **Prompt:** un extracto de tu `/speckit-specify` y la técnica: modo Plan, la spec de CUM como ejemplo de formato y la prohibición de decidir el alcance de RF-DON-06 a 09.
- **Respuesta:** la spec que salió y el hallazgo de que el *fake* de inventario no cumple ESC-DON-13.
- **Qué falló:**
  - **AL:** la spec y las respuestas salieron con partes en inglés y tuviste que pedir que quedara en español. Es el mismo problema que PL-DON-14 dejó sin corregir en la constitución.
  - **AM:** cerré por mi cuenta la decisión de publicar todo o nada, contra `AGENTS.md` §5 regla 3. Tú elegiste la opción B.
- **Aclaraciones:** tus cuatro decisiones. Anoté que ampliaste el alcance de las alertas frente a lo que yo recomendaba.
- **Verificación y artefactos:** cómo se comprobó la spec y qué archivos se crearon. También quedaron los dos cambios que tendrían que hacer Jose y David en `shared/`.

**Algo para que revises:** la letra **AI** está repetida en la bitácora, en PL-DON-12 y en PL-DON-14. No la cambié, porque es una entrada ya escrita; si quieres, renombro la de PL-DON-14.

No he hecho commit. Los cambios pendientes son la carpeta `specs/002-donations-inventory/`, `.specify/feature.json` y la bitácora. ¿Hago el commit, por ejemplo con el mensaje `docs(don): agrega la spec de E2 con /speckit-specify`?

**Herramientas usadas:**

- `Bash`: List logbook entries and show the latest one
- `Bash`: Check logbook header and file ending
- `Bash`: Append PL-DON-15 entry to the DON logbook

## Usuario (2026-12-07 02:57 UTC)

> Antes de hacer commit, incorpora esto: 
>
> [Texto pegado]
>
> 1. Trae develop a esta rama (la PR #14 ya se fusionó):
>    git fetch origin && git merge origin/develop
>    Los archivos sin commit de specs/ no chocan con el merge. Confirma que
>    .specify/memory/constitution.md quedó con el principio I corregido
>    ("carpeta con número fijo (001 IAM, 002 DON, 003 RES, 004 CUM)").
>
> 2. Corrige specs/002-donations-inventory/spec.md sin volver a ejecutar /speckit-specify:
>    a) En "Supuestos", la línea "Publicación atómica por donación" es una decisión que
>       no está en docs/specs/donations-inventory/. Quítala de Supuestos y conviértela en
>       un requisito con marcador:
>       FR-017 (RF-DON-01, I-DON-1): [NECESITA ACLARACIÓN: si un lote de la donación no
>       cumple las invariantes, ¿no se publica ninguno (todo o nada) o se publican los
>       válidos y se devuelven los motivos de los demás?]
>       Ajusta el caso borde que remite a Supuestos para que remita a FR-017.
>    b) En FR-016, agrega que RF-DON-08 y RF-DON-09 son "Posterior" en la E1
>       (requirements.md), así que la propuesta es dejarlos fuera de la E2 y solo
>       confirmarlo en clarify.
>    c) En checklists/requirements.md, actualiza la nota: quedan 4 marcadores
>       (FR-014 a FR-017).
>
> 3. Registra en docs/specs/donations-inventory/prompt-logbook.md la entrada PL-DON-16
>    (la 15 ya existe): el prompt de /speckit-specify, el resultado, la revisión (los 25
>    ESC-DON citados coinciden con scenarios.feature) y lo que falló: la IA convirtió en
>    supuesto una decisión abierta (publicación atómica), contra la regla 3 de AGENTS.md §5;
>    se corrigió como FR-017 sin volver a ejecutar.
>
> 4. Commit en esta rama: "docs(don): especifica DON para la E2 con Spec Kit".
>    No hagas push; lo hago yo.
>
> [Fin del texto pegado]

## Claude

Primero hago el paso 1 (traer `develop`); después reviso los pasos 2 y 3 contra el estado actual de la spec.

`develop` también modificó la bitácora de DON. Reviso qué cambió allí antes de seguir.

`develop` ya trae su propia **PL-DON-15** (la revisión de la PR #14), así que la mía pasa a ser PL-DON-16. Guardo mi cambio aparte, hago el merge y lo vuelvo a aplicar.

`.specify/feature.json` está ignorado por el `.gitignore` de Spec Kit; es estado local. Corrijo la bitácora para no presentarlo como un archivo versionado y hago el commit.

Hice el commit `3061f5b` («docs(don): especifica DON para la E2 con Spec Kit») en `feature/donations-inventory-sdd`. No hice push.

1. **Merge de `develop`:** entró directo (*fast-forward*) hasta `ba424fc`, que incluye la PR #14. El principio I de la constitución ya dice «carpeta con número fijo (001 IAM, 002 DON, 003 RES, 004 CUM)».
2. **Spec:** no se tocó, como elegiste. Conserva tus decisiones: la opción B (publicar los lotes válidos), las alertas sin correo, y el cierre, el retiro y la extensión documentados como futuro. No quedan marcadores.
3. **Bitácora:** `develop` ya traía una PL-DON-15 propia de la PR #14, así que mi entrada quedó como **PL-DON-16**.
   - Le agregué la revisión: los 32 ESC-DON citados de forma explícita, y los que van en rangos, coinciden con `scenarios.feature`. El «25» de tus instrucciones venía de una versión anterior de la spec.
   - También anoté que esas instrucciones pedían reabrir las preguntas y que decidiste conservar las respuestas.
   - Las letras de falla AL y AM no estaban usadas.
4. **El commit incluye** `spec.md`, `checklists/requirements.md` y la bitácora. `.specify/feature.json` no entró porque el `.gitignore` de Spec Kit lo ignora; es estado local, y lo aclaré en la bitácora.

En la bitácora, después del merge, quedan dos letras de falla repetidas: **AI** (PL-DON-12 y 14) y **AJ** (PL-DON-12 y 15). No las cambié porque son entradas ya publicadas.

El siguiente paso es `/speckit-plan`.

**Herramientas usadas:**

- `Bash`: Fetch and merge origin/develop into current branch
- `Bash`: Inspect develop's changes, especially the DON logbook
- `Bash`: Save my logbook entry before resetting the file
- `Bash`: Move saved entry to scratchpad, reset logbook, merge develop, check constitution
- `AskUserQuestion`
- `Bash`: Count and verify ESC-DON IDs cited in the spec
- `Bash`: Append the entry renumbered as PL-DON-16 with review note
- `Bash`: Check status and whether feature.json is ignored
- `Bash`: Fix artifact note and commit the DON spec

## Usuario (2026-12-07 03:05 UTC)

> /speckit-clarify

## Claude

Ya revisé la spec completa. Encontré pocas ambigüedades que cambien las pruebas o el diseño; esta es la primera.

**Pregunta:** si el donante declara una ventana de recogida que termina después del plazo de aprovechamiento, ¿se rechaza el lote o se publica igual? (FR-001, I-LOT-4)

**Por qué importa:** E1 dejó este caso sin escenario («pendiente de decisión», P-DON-05 punto 2, con Jose). Lo que se decida cambia la validación al publicar y su prueba.

Contexto del código: en `develop`, RES ya calcula el vencimiento de la reserva como el mínimo entre el fin de la ventana y el plazo de aprovechamiento. Por eso RES funciona con cualquiera de las dos opciones.

**Recomendación: opción A.** `domain.md` ya la escribe como invariante (I-LOT-4) y T1 la exige al publicar. Además evita ofrecer horas de recogida en las que el lote ya no se puede recoger.

| Opción | Descripción |
|--------|-------------|
| A | Se rechaza: la ventana debe empezar antes de terminar y su fin no puede superar el plazo de aprovechamiento. El lote queda en `Borrador` con el motivo. |
| B | Se acepta tal cual; la recogida queda limitada por el plazo (lo que ya hace RES). Solo se exige que el inicio sea anterior al fin. |
| C | Se acepta, pero el sistema recorta el fin de la ventana al plazo de aprovechamiento y lo informa en la respuesta. |
| Corta | Otra respuesta (≤ 5 palabras). |

Responde con la letra (p. ej. «A»), di «sí» o «recomendada» para aceptar la recomendación, o da tu propia respuesta corta.

**Herramientas usadas:**

- `Bash`: Check hooks and get feature paths
- `Read`: specs\002-donations-inventory\spec.md
- `Bash`: Check catalog filter meaning and RES window handling
- `Bash`: See how RES uses pickup window and deadline
- `Bash`: Read RES window and deadline checks

## Usuario (2026-12-07 03:10 UTC)

> Si

## Claude

Guardé la respuesta en la spec. Sigue la segunda pregunta.

**Pregunta:** ¿quién puede consultar el catálogo de lotes disponibles? (FR-004)

**Por qué importa:** hay una contradicción dentro de la spec. FR-004 (como RF-DON-05 de E1) dice «receptoras y administradores», pero SC-006 dice que el donante «ve su lote en el catálogo». Además, lo que se decida fija la regla de autorización y sus pruebas.

**Recomendación: opción B.** Cualquier usuario autenticado puede verlo: el catálogo no muestra datos sensibles y así el donante comprueba que su lote quedó publicado. Reservar sí sigue exigiendo una receptora verificada, porque eso lo controla RES con la acción `RESERVAR` de IAM.

| Opción | Descripción |
|--------|-------------|
| A | Solo receptoras (verificadas o no) y administradores, como dice E1; SC-006 se corrige para que el donante verifique su publicación con la respuesta de publicar. |
| B | Cualquier usuario autenticado (donante, receptora, administrador); se ajusta FR-004. |
| C | Solo receptoras verificadas y administradores; una receptora aún no verificada no ve el catálogo. |
| Corta | Otra respuesta (≤ 5 palabras). |

Responde con la letra, di «sí» o «recomendada», o da tu propia respuesta corta.

**Herramientas usadas:**

- `Bash`: Locate end of user story 2 scenarios
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md
- `Edit`: specs\002-donations-inventory\spec.md

## Usuario (2026-12-07 03:12 UTC)

> Si

## Claude

La respuesta quedó guardada: ajusté FR-004 y la historia 3, y agregué un escenario para el donante y otro para una petición sin autenticar. Tercera pregunta.

**Pregunta:** ¿qué significa en el catálogo el filtro «por disponibilidad»? (FR-004, RF-DON-05)

**Por qué importa:** la propuesta y E1 lo nombran («filtros por municipio, categoría y disponibilidad») pero no lo definen. Como el catálogo ya oculta los lotes con 0 disponibles, sin una definición no hay forma de escribir su prueba.

**Recomendación: opción A.** Es lo que necesita una receptora para no ver lotes demasiado pequeños para su comedor. Es fácil de probar y no depende de horarios.

| Opción | Descripción |
|--------|-------------|
| A | Cantidad mínima: la receptora indica un mínimo de unidades disponibles y solo ve los lotes que lo alcanzan. |
| B | Fecha de recogida: la receptora indica un día y solo ve los lotes cuya ventana de recogida cae ese día. |
| C | Se quita el filtro: «disponibilidad» ya se cumple porque el catálogo solo muestra lotes con disponible mayor que 0. |
| Corta | Otra respuesta (≤ 5 palabras). |

Responde con la letra, di «sí» o «recomendada», o da tu propia respuesta corta.

**Herramientas usadas:**

- `Bash`: Apply catalog access clarification
- `Bash`: Tidy story 3 text and add donor catalog scenario

## Usuario (2026-12-07 03:14 UTC)

> Si

## Claude

Guardado: FR-004 define el filtro como cantidad mínima disponible, agregué un escenario de 8 frente a 25 unidades y la historia 3 quedó ajustada. Cuarta pregunta.

**Pregunta:** ¿la unidad de un lote se elige de una lista cerrada o el donante la escribe libremente? (FR-001, `domain.md` §3.1)

**Por qué importa:** `domain.md` la deja `[PENDIENTE: equipo]`. Con texto libre aparecen «kg», «Kg» y «kilos» como unidades distintas, lo que confunde el catálogo, el filtro de cantidad mínima y los reportes. La decisión también fija qué se valida al publicar.

**Recomendación: opción A.** Una lista corta evita variantes de escritura y se valida fácil. Ampliarla después no rompe nada, y el peso real para los indicadores de CUM ya viaja aparte en el peso unitario en kg.

| Opción | Descripción |
|--------|-------------|
| A | Lista cerrada: `unidad`, `kg`, `litro`, `paquete`; cualquier otra se rechaza con su motivo. |
| B | Texto libre, solo con espacios y mayúsculas normalizados (el `[PENDIENTE]` de `domain.md` sigue abierto). |
| C | Lista cerrada distinta (indícala en la respuesta corta). |
| Corta | Otra respuesta (≤ 5 palabras). |

Responde con la letra, di «sí» o «recomendada», o da tu propia respuesta corta.

**Herramientas usadas:**

- `Bash`: Show current FR-004 text
- `Bash`: Apply availability filter clarification

## Usuario (2026-12-07 03:15 UTC)

> Si

## Claude

Guardado: FR-001 valida la unidad, agregué el escenario 10 («kilos» se rechaza, «kg» se publica) y actualicé Supuestos. Última pregunta.

**Pregunta:** ¿el donante tiene en E2 una consulta de «mis lotes», con el estado, el disponible y el motivo de los que quedaron en `Borrador`? (FR-001, historia 2)

**Por qué importa:** con la publicación lote por lote, un lote rechazado queda en `Borrador` y no aparece en el catálogo. Sin esta consulta, el donante solo conoce el motivo por la respuesta de publicar y tampoco puede ver cuánto le queda disponible después de las reservas, algo útil para mostrar el flujo de punta a punta.

**Recomendación: opción A.** Es una consulta de solo lectura, barata de construir, que hace visibles los borradores y el efecto de las reservas sobre el inventario. No es la edición de borradores, que sigue siendo `Posterior`.

| Opción | Descripción |
|--------|-------------|
| A | Sí: el donante consulta sus lotes (todos los estados) con disponible, comprometido, entregado y motivo si está en `Borrador`; solo ve los de su organización. |
| B | No en E2: basta con la respuesta de publicar, el catálogo y la bandeja de avisos. |
| C | Sí, y también el administrador puede consultar los lotes de cualquier donante. |
| Corta | Otra respuesta (≤ 5 palabras). |

Responde con la letra, di «sí» o «recomendada», o da tu propia respuesta corta.

**Herramientas usadas:**

- `Bash`: Apply admitted units clarification

## Usuario (2026-12-07 03:18 UTC)

> Si

## Claude

Terminé la clarificación: hice las 5 preguntas y respondiste las 5, todas con la opción recomendada. Los cambios están en `specs/002-donations-inventory/spec.md`.

**Qué decidiste:**
1. **Ventana de recogida:** si termina después del plazo de aprovechamiento, el lote se rechaza (I-LOT-4) y no se recorta.
2. **Catálogo:** lo puede consultar cualquier usuario autenticado. Esto resuelve la contradicción entre FR-004 y SC-006.
3. **Filtro «por disponibilidad»:** es una cantidad mínima de unidades disponibles.
4. **Unidades:** lista cerrada de `unidad`, `kg`, `litro` y `paquete`.
5. **Mis lotes:** el donante tiene una consulta de solo lectura de sus lotes, con cantidades y el motivo de los `Borrador` (FR-019 nuevo).

**Secciones modificadas:** historias 2 y 3 (escenarios 9, 10 y 11 de publicación; 4 y 5 del catálogo), Requisitos funcionales (FR-001, FR-004 y FR-019 nuevo), Supuestos (unidades y lotes en `Borrador`) y Aclaraciones, que ya suma 9 respuestas.

**Lista de verificación:** pasa 16 de 16 antes y después, sin cambios ni regresiones.

**Cobertura:**

| Categoría | Estado |
|---|---|
| Alcance y comportamiento | Resuelto |
| Roles y autorización | Resuelto (acceso al catálogo y a los lotes propios) |
| Modelo de datos (unidades) | Resuelto |
| Estados y transiciones | Claro |
| Flujos de usuario y errores | Resuelto (ventana, unidad y consulta del donante) |
| No funcionales (rendimiento, disponibilidad) | Claro (NFR-DON-01 y 02) |
| Observabilidad y seguridad | Claro (lo cubre la constitución) |
| Integraciones (RES, CUM, IAM) | Claro |
| Casos borde y concurrencia | Claro |
| Terminología | Claro |
| Pendientes | Quedan el `[PENDIENTE]` de I-LOT-8 (va con la extensión del plazo, futuro) y el de las unidades en `domain.md` (ver abajo) |

**Pendiente en E1:** según la constitución (principio I), cuando una decisión cambia o completa una regla de E1, la spec de E1 se actualiza en el mismo cambio. Cuatro decisiones de hoy no están todavía en `docs/specs/donations-inventory/`:
- RF-DON-05 sigue diciendo «receptoras y administradores».
- El `[PENDIENTE]` de las unidades en `domain.md` §3.1 sigue abierto.
- El punto 2 de P-DON-05 (la ventana de recogida) figura como pendiente.
- La consulta «mis lotes» no existe en E1.

Como es tu contexto, puedo hacer ese ajuste (`domain.md`, `requirements.md`, escenarios y `traceability.csv`) antes de `/speckit-plan`. El punto de la ventana conviene confirmarlo con Jose, porque P-DON-05 estaba abierto con él.

No hice commit. El siguiente paso es `/speckit-plan`.

**Herramientas usadas:**

- `Bash`: Apply donor lots query clarification and validate

## Usuario (2026-12-07 03:21 UTC)

> Si actualiza y haz commit, entregame un resumen de lo decidido

## Claude

Actualizo la spec de E1. Primero reviso el formato de la trazabilidad y del auditor de RTM.

Now I'll edit `scenarios.feature`, `requirements.md`, `traceability.csv` and `domain.md`.

The auditor reports 0 errors. The 5 warnings say only that the consolidated `rtm.csv` is out of date; Jose regenerates it. Next I check the diagrams and point the spec to the new IDs.

Hice el commit `60fc6a0` en `feature/donations-inventory-sdd`, sin push. Actualicé la spec de E1 y registré la sesión en la bitácora como PL-DON-17.

## Resumen de lo decidido para DON en la E2

**Qué se construye**

| Tema | Decisión |
|---|---|
| Inventario para RES | El adaptador real de `GestionInventario`, que reemplaza al *fake*. Comprometer bloquea el lote y no permite pasar del disponible. Con la misma clave y el mismo contenido devuelve la misma asignación; con la misma clave y otro contenido, conflicto. Liberar o consumir dos veces es conflicto. Cada operación registra su evento en la misma transacción. |
| Publicación | Una donación con uno o varios lotes. Cada lote se evalúa por separado: los válidos se publican y los inválidos quedan en `Borrador` con su motivo. No espera a CUM. IAM autoriza a toda la donación. |
| Ventana de recogida | Si termina después del plazo de aprovechamiento, el lote se rechaza y la ventana no se recorta. |
| Unidades | Lista cerrada: `unidad`, `kg`, `litro`, `paquete`. |
| Catálogo | Lo consulta cualquier usuario autenticado. Filtros por municipio, categoría y cantidad mínima disponible. Se ordena por la fecha límite más próxima y la elegibilidad se calcula con la hora del momento. |
| Mis lotes | El donante ve los lotes de su organización en todos los estados, con sus cantidades y el motivo de los que quedaron en `Borrador`. Es solo lectura (RF-DON-10, nuevo). |
| Categorías | Se exponen a CUM en solo lectura. |
| Alertas | Alerta al publicar si faltan menos de 5 días para la fecha límite. Bandeja de avisos en la plataforma. Revisión cada hora con la alerta al cruzar el umbral y el recordatorio de 24 h, cada aviso una sola vez. La revisión cada hora se hace si alcanza el tiempo. |

**Qué queda fuera**
- **Pendiente si alcanza el tiempo:** el correo, incluido el resumen diario y los reintentos.
- **Futuro:** el cierre y el vencimiento de lotes, el aviso de cierre, el retiro y la extensión del plazo.

**Cambios en la spec de E1**
- `domain.md`: las unidades, I-LOT-4, el puerto `ConsultaLotesDonante` y los pendientes.
- `requirements.md`: RF-DON-01, RF-DON-05 y RF-DON-10 nuevo.
- `scenarios.feature`: ESC-DON-44 a 47.
- `traceability.csv`: las filas de RF-DON-01, 05 y 10.

**Verificación:** `audit_rtm.py` da 0 errores y 5 avisos. Los avisos solo dicen que `rtm.csv` consolidado está desactualizado.

**Lo que depende de otros**
- **Jose:**
  - regenerar `rtm.csv` con `audit_rtm.py --write`, porque él consolida la RTM;
  - enterarse de la decisión de la ventana, que no cambia RES;
  - revisar el código de error nuevo cuando se reutiliza una clave de idempotencia.
- **David:** el puerto `CatalogoCategorias` va por PR a `shared/`.

El siguiente paso es `/speckit-plan`.

**Herramientas usadas:**

- `Bash`: Inspect traceability, RTM and feature structure
- `Bash`: Check RTM ownership, feature background and auditor usage
- `Bash`: Run the RTM auditor baseline
- `Bash`: Read scenario style and find catalog actor mentions
- `Bash`: Add ESC-DON-44 to 47 to the E1 feature file
- `Bash`: Drop unrelated rule tag and check line endings
- `Bash`: Update requirements, domain and traceability; run RTM auditor
- `Bash`: Check diagrams and link spec to new E1 scenario IDs
- `Bash`: Add PL-DON-17 logbook entry and review changes
- `Bash`: Verify CSV diff and commit the clarification
