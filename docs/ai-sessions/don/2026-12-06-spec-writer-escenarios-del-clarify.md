# Sesión de DON: escenarios de E1 para el clarify con spec-writer

## Usuario (2026-12-07 03:40 UTC)

> /clear

## Usuario (2026-12-07 03:40 UTC)

> [Texto pegado]
>
> Usa la Skill .opencode/skills/spec-writer (cadena de cambio; edita lo mínimo y conserva los
> IDs). Rama: feature/donations-inventory-sdd. Contexto: DON.
>
> Cambio: la spec de E2 (specs/002-donations-inventory/spec.md) tiene escenarios de aceptación
> sin ID que no existen en docs/specs/donations-inventory/scenarios.feature. Todos vienen de
> decisiones ya tomadas por Kelly en /speckit-clarify (PL-DON-17); no reabras ninguna.
>
> 1. Agrega a scenarios.feature estos escenarios, con el siguiente número libre (desde
>    ESC-DON-48), datos concretos, `# language: es` y un comportamiento por escenario:
>    a) Publicación lote por lote (spec, historia 2, escenario 8): donación con tres lotes
>       donde solo el segundo tiene la fecha límite pasada → el primero y el tercero quedan
>       `Publicado` con su `LotePublicado`; el segundo queda en `Borrador` con su motivo
>       (I-LOT-1), no aparece en el catálogo, y la respuesta informa el estado de cada lote.
>       @RF-DON-01.
>    b) IAM niega la publicación (historia 2, escenario 7): actor sin autorización para
>       publicar por esa organización → se niega sin crear la donación ni los lotes
>       (I-DON-2). @RF-DON-01.
>    c) Elegibilidad por la hora en el catálogo (historia 3, escenario 3): lote `Publicado`
>       cuyo plazo de aprovechamiento ya se cumplió aunque su estado guardado no cambió →
>       no aparece en el catálogo (domain.md §3.4). @RF-DON-05.
>    d) Catálogo para cualquier usuario autenticado (historia 3, escenario 4): un donante
>       autenticado consulta el catálogo y ve los lotes elegibles, incluido el que acaba de
>       publicar. @RF-DON-05.
>    e) Categorías para CUM (historia 4): CUM consulta las categorías admitidas y recibe
>       CAT-01 a CAT-06 con su nombre y la indicación de que ninguna requiere cadena de frío
>       (domain.md §3.3).
>    Etiqueta cada uno con su @RF y con una @RN solo si el texto de la regla cubre ese
>    comportamiento (restricción de spec-writer: nada de reglas por analogía).
>
> 2. El escenario (e) no tiene requisito en E1. Con autorización de Kelly (decisión de
>    clarify, PL-DON-17), crea en requirements.md el RF-DON-11 "Exponer las categorías
>    admitidas a CUM" (prioridad MVP, puerto CatalogoCategorias de domain.md §5, solo
>    lectura) con su escenario, y su fila en la tabla resumen y en traceability.csv.
>
> 3. Actualiza la fila de RF-DON-01 y la de RF-DON-05 en requirements.md (criterios de
>    aceptación) y en traceability.csv con los ESC nuevos.
>
> 4. En specs/002-donations-inventory/spec.md:
>    - pon el ESC-DON nuevo al inicio de cada uno de esos cinco escenarios (como ya hacen
>      los demás), y cambia la referencia de la historia 4 de "domain.md §5,
>      CatalogoCategorias" a RF-DON-11;
>    - agrega a "Supuestos": un lote que queda en `Borrador` no se puede editar ni volver a
>      publicar (editar es Posterior en E1, domain.md §3.1); el donante publica una donación
>      nueva con el lote corregido.
>
> 5. Comprueba la alcanzabilidad de cada escenario contra domain.md (paso 4 de spec-writer)
>    y ejecuta python .opencode/skills/rtm-auditor/scripts/audit_rtm.py: 0 errores (los
>    avisos de rtm.csv desactualizado son esperados; la RTM consolidada la regenera Jose).
>
> 6. Registra PL-DON-18 en docs/specs/donations-inventory/prompt-logbook.md con este
>    prompt, el resultado, el reporte de spec-writer y lo que haya fallado.
>
> 7. Commit: "docs(don): agrega escenarios para las decisiones del clarify de E2".
>    No hagas push.
>
> No toques archivos de otros contextos ni shared/.
>
> [Fin del texto pegado]

## Claude

Leyendo las reglas RN de la propuesta y las secciones de dominio para comprobar alcanzabilidad y etiquetas.

Numbers 48–52 are free. Editing `scenarios.feature`.

Now `requirements.md` and `traceability.csv`.

Now the E2 spec.

0 errors, 6 expected `rtm.csv` warnings. Small extra fix: FR-013 should also cite RF-DON-11. Then the logbook.

Diff looks right. Committing without the AI co-author line, as `AGENTS.md` §5.7 requires.

Listo. Hice el commit `7ddf855` («docs(don): agrega escenarios para las decisiones del clarify de E2») en `feature/donations-inventory-sdd`, sin push y sin la línea de coautoría de la IA (AGENTS.md §5.7). `audit_rtm.py` da **0 errores** y 6 avisos `CONSOLIDADA_*`, que son los esperados porque Jose regenera `rtm.csv`. DON queda con 13 requisitos y 52 escenarios.

**Escenarios nuevos en `scenarios.feature`**
| ID | Requisito | Regla | Qué comprueba |
|---|---|---|---|
| ESC-DON-48 | RF-DON-01 | @RN-03 | Donación con L-30, L-31 y L-32: el L-31 tiene la fecha límite pasada y queda en `Borrador` con su motivo y fuera del catálogo. Los otros dos quedan `Publicado`, cada uno con su `LotePublicado`, y la respuesta informa el estado de cada lote |
| ESC-DON-49 | RF-DON-01 | — | IAM no autoriza al actor: no se crea la donación ni sus lotes y no se emite ningún evento |
| ESC-DON-50 | RF-DON-05 | @RN-05 | Un lote guardado como `Publicado` cuyo plazo ya se cumplió no aparece en el catálogo |
| ESC-DON-51 | RF-DON-05 | — | Un donante autenticado ve en el catálogo su lote L-08 y el L-09 de otro donante |
| ESC-DON-52 | RF-DON-11 | — | CUM recibe CAT-01 a CAT-06 con el nombre de `domain.md` §3.3 y «no» en cadena de frío |

**Etiquetas de reglas que no puse.** No usé RN-01 en el 49: esa regla habla de organizaciones verificadas, y ese criterio es justamente lo que sigue pendiente en P-DON-01. En el 51 ninguna regla trata quién puede consultar el catálogo. En el 52, RN-03 se aplica al publicar, no a la consulta de categorías.

**Otros cambios**
- `requirements.md`: agregué RF-DON-11 (MVP, puerto `CatalogoCategorias`, solo lectura) a la tabla resumen y como sección propia. Actualicé los criterios de RF-DON-01 y RF-DON-05.
- `traceability.csv`: actualicé las filas de RF-DON-01 y RF-DON-05 y agregué la de RF-DON-11.
- `spec.md`: cada uno de los cinco escenarios lleva su ESC-DON, y la historia 4 remite a RF-DON-11.
- La bitácora tiene la entrada PL-DON-18, con el prompt, el reporte de `spec-writer`, la alcanzabilidad de cada escenario y lo que quedó incompleto.
- Comprobé contra `domain.md` que los cinco escenarios pueden ocurrir; no encontré casos inalcanzables.

**Cambios que no pediste**
- Reescribí la fila de P-DON-01 en «Escenarios pendientes de decisión» de `requirements.md`. Decía que la publicación de un donante no habilitado no tenía escenario, y ahora ESC-DON-49 la cubre. Lo que sigue pendiente es solo el criterio con que IAM habilita al donante.
- En `spec.md`, FR-013 ahora cita también RF-DON-11.

**Cosas que no hice o que faltan**
- **No agregué el supuesto que pediste en `spec.md`.** Ya estaba en «Supuestos», en el punto de la publicación lote por lote: el `Borrador` no se edita ni se vuelve a publicar, y el donante lo corrige en una donación nueva, citando `domain.md` §3.1 y §3.4. Para no duplicarlo lo dejé como estaba. Si prefieres verlo como un punto aparte, lo separo.
- **El escenario 4 de la historia 3 sigue cubierto solo en parte.** También dice «una petición sin autenticar se rechaza», y ESC-DON-51 cubre solo al donante autenticado, para mantener un comportamiento por escenario. El rechazo sin autenticación sigue sin ESC; tú decides si lleva uno propio.

**Herramientas usadas:**

- `Bash`: Read spec-writer skill and list DON files
- `Bash`: Read DON requirements and traceability
- `Bash`: Read DON scenarios feature file
- `Bash`: Read E2 spec for DON
- `Bash`: Locate relevant sections in domain.md
- `Bash`: Read business rules and Donacion/Categoria sections
- `Bash`: Read latest logbook entry PL-DON-17
- `Bash`: Verify R-PRE-2 exists and ESC 48+ unused
- `Edit`: docs\specs\donations-inventory\scenarios.feature
- `Edit`: docs\specs\donations-inventory\scenarios.feature
- `Edit`: docs\specs\donations-inventory\scenarios.feature
- `Bash`: Update requirements and traceability for new scenarios
- `Bash`: Prefix ESC IDs in E2 spec and run RTM audit
- `Bash`: Cite RF-DON-11 in FR-013 and add PL-DON-18 logbook entry
- `Bash`: Commit DON spec changes

## Usuario (2026-12-07 03:43 UTC)

> Sobre el rechazo sin autenticación, mi recomendación es no darle un ESC en DON. Ese comportamiento no es de tu contexto: lo resuelve la base común de la Fase 0 (obtener_actor responde 401 con actor_requerido) y ya tiene pruebas en tests/shared/ (test_http_comun.py y test_fakes_contratos.py). Basta con ajustar la frase de la spec (historia 3, escenario 4, línea 128) para que diga que lo cubre la base común. Por ejemplo: "una petición sin autenticar se rechaza con 401 por la base común (shared, Fase 0); no es un escenario de DON". Es un cambio de una línea; puedes hacerlo al inicio de la sesión de plan.

## Claude

De acuerdo: no hace falta un ESC en DON. Revisé el código y lo confirma, con dos matices.

**Lo que se confirma**
- `obtener_actor` es una dependencia de la base común (`src/rescate/shared/dependencias.py:39`). En modo fake usa `actor_desde_cabeceras`, que lanza `NoAutenticado("actor_requerido")` si faltan las cabeceras (`src/rescate/shared/fakes.py:115`).
- `shared/api.py:41` convierte `NoAutenticado` en una respuesta 401.
- `tests/shared/test_http_comun.py:72` prueba justo ese caso: petición anónima → 401 con `actor_requerido`.

**Matices para la frase**
1. **`test_fakes_contratos.py` no prueba este rechazo.** No menciona ni `NoAutenticado` ni `actor_requerido`, así que la prueba que existe es solo la de `test_http_comun.py`. Conviene citar solo esa.
2. **DON tiene que usar la dependencia.** La base común rechaza la petición solo si el endpoint del catálogo pide `deps.obtener_actor`. Esa obligación es de DON y vale la pena dejarla como tarea en el plan, por ejemplo: «el endpoint del catálogo pide el actor con `deps.obtener_actor`».

Además, fuera del modo fake, el proveedor del actor lo pone IAM, así que «base común (shared, Fase 0)» es exacto para el mecanismo y para el 401, no para quién autentica.

Una redacción posible para la línea 128:

> …**Entonces** ve su lote. Una petición sin autenticar se rechaza con 401 `actor_requerido` en la base común (`shared`, Fase 0; `tests/shared/test_http_comun.py`); no es un escenario de DON.

Como propones, no toco la spec ahora: hago este cambio al inicio de la sesión de `/speckit-plan`. Al hacerlo, actualizo también la nota de PL-DON-18 que lo deja abierto.

**Herramientas usadas:**

- `Grep`: actor_requerido
- `Grep`: def obtener_actor|NoAutenticado|actor_requerido|anonim
- `Bash`: Check how unauthenticated requests are rejected
