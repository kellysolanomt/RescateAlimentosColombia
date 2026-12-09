# Sesión de DON: constitución con /speckit-constitution

## Usuario (2026-12-06 23:27 UTC)

> /clear

## Usuario (2026-12-06 23:27 UTC)

> [Texto pegado]
>
> /speckit-constitution
> Constitución de RescateAlimentos Colombia (UNAL ISIA 2026-II, Grupo 2), en español.
>
> Antes de escribir el archivo, muéstrame el borrador completo y espera mi aprobación.
>
> Fuentes obligatorias (lee antes de redactar): AGENTS.md,
> docs/architecture/adr/ADR-001.md, ADR-002.md, ADR-003.md y ADR-005.md,
> docs/architecture/contratos-frontera.md, docs/plan/plan-entrega-2.md (sección
> "Flujo SDD con Spec Kit") y docs/plan/propuesta.md §7 (reglas RN) y §8 (stack).
> La constitución adopta decisiones ya justificadas en esas fuentes: no inventes reglas
> nuevas ni repitas el detalle de las ADR; enlázalas.
>
> Principios (uno por sección, cada uno con reglas verificables y su fuente):
> I. Especificación primero y trazable: cada contexto pasa por specify → clarify → plan →
>    tasks → analyze → implement en specs/001-iam, 002-don, 003-res, 004-cum. spec.md
>    referencia los IDs de E1 (RF-, NFR-, RN-, ESC-) en vez de copiarlos; las pruebas BDD
>    conservan las etiquetas @RF-…. Lo generado antes de tener spec se marca como
> /speckit-constitution
> Constitución de RescateAlimentos Colombia (UNAL ISIA 2026-II, Grupo 2), en español.
>
> Antes de escribir el archivo, muéstrame el borrador completo y espera mi aprobación.
>
> Fuentes obligatorias (lee antes de redactar): AGENTS.md,
> docs/architecture/adr/ADR-001.md, ADR-002.md, ADR-003.md y ADR-005.md,
> docs/architecture/contratos-frontera.md, docs/plan/plan-entrega-2.md (sección
> "Flujo SDD con Spec Kit") y docs/plan/propuesta.md §7 (reglas RN) y §8 (stack).
> La constitución adopta decisiones ya justificadas en esas fuentes: no inventes reglas
> nuevas ni repitas el detalle de las ADR; enlázalas.
>
> Principios (uno por sección, cada uno con reglas verificables y su fuente):
> I. Especificación primero y trazable: cada contexto pasa por specify → clarify → plan →
>    tasks → analyze → implement en specs/001-iam, 002-don, 003-res, 004-cum. spec.md
>    referencia los IDs de E1 (RF-, NFR-, RN-, ESC-) en vez de copiarlos; las pruebas BDD
>    conservan las etiquetas @RF-…. Lo generado antes de tener spec se marca como
>    especificación posterior al código.
> II. Monolito modular hexagonal (ADR-001): las reglas de dependencia por capa y por
>    contexto; las verifica la Skill skills/hexagonal-guard.
> III. Datos por contexto (ADR-002): un esquema por contexto, sin FK, joins ni lecturas
>    entre esquemas; migraciones propias que solo tocan su esquema.
> IV. Contratos de frontera estables: los contextos solo se comunican por
>    shared/contratos (puertos en proceso) y eventos con outbox (ADR-003); un cambio de
>    contrato va por PR a shared/ con revisión de quien lo implementa y quien lo consume;
>    los consumidores deduplican por idEvento.
> V. IA complementaria (RN-09): la IA solo vive en un adaptador de CUM detrás de un puerto,
>    con timeout y fallback a reglas; nunca certifica inocuidad ni bloquea el flujo.
> VI. Calidad y operación verificables: pytest y pytest-bdd, Ruff, errores de negocio con
>    código estable traducidos a HTTP solo en el adaptador, logs JSON con request_id,
>    503 rápido ante caída de la base (ADR-005). Los NFR son objetivos, nunca mediciones
>    inventadas.
> VII. Código 100 % generado con IA bajo revisión humana: nadie escribe código a mano; cada
>    error de la IA va a skills/revision-humana.md (RH-<CTX>-NN); sin marcas de autoría
>    de IA en commits, archivos ni PR.
>
> Secciones adicionales:
> - Restricciones técnicas: Python 3.12 con uv, FastAPI, PostgreSQL 16 con pgvector,
>   Docker Compose (tal como están en pyproject.toml y docker-compose.yml).
> - Flujo de trabajo: ramas feature/* → develop → entregable-2; revisión cruzada según
>   AGENTS.md §6.
> - Gobernanza: la constitución prevalece sobre plan.md y tasks.md; se enmienda por PR
>   revisada por el equipo, con versión semántica; las ADR no se reescriben, se reemplazan
>   con una ADR nueva.
>
> Versión 1.0.0; fecha de ratificación y de última enmienda: 2026-12-06.
> Conciso: cada principio en pocas líneas, sin relleno. Lo que no puedas sustentar con las
> fuentes, márcalo TODO con la razón.
>    con timeout y fallback a reglas; nunca certifica inocuidad ni bloquea el flujo.
> VI. Calidad y operación verificables: pytest y pytest-bdd, Ruff, errores de negocio con
>    código estable traducidos a HTTP solo en el adaptador, logs JSON con request_id,
>    503 rápido ante caída de la base (ADR-005). Los NFR s
>   Docker Compose (tal como están en pyproject.toml y doc
>
> [Fin del texto pegado]

## Claude

Ya leí todas las fuentes y redacto el borrador en el archivo del plan para que lo apruebes.

Uso la herramienta Write directamente.

Escribí la constitución aprobada en `.specify/memory/constitution.md` sin cambios respecto al borrador. No quedan marcadores de la plantilla. Lo único entre corchetes es la cita intencional del `[PENDIENTE]` de la regla 5 de ADR-002. El archivo comienza con el informe de impacto, la versión del pie coincide con él (1.0.0) y las fechas de ratificación y última enmienda son 2026-12-06.

**Versión 1.0.0:** es la primera adopción; antes solo existía la plantilla vacía de Spec Kit.

**TODO que deja abiertos el texto:**
- `TODO(PYTEST_BDD)`: pytest-bdd todavía no está en `pyproject.toml`. Entra con la Skill `spec-to-tests`.
- `TODO(ADR_004)` y `TODO(ADR_007)`: las ADR de IA y de observabilidad aún no existen en `docs/architecture/adr/`, aunque `AGENTS.md` §8 ya cita ADR-007.
- `TODO(ESTADO_ADR)`: ADR-001, 002, 003 y 005 siguen en estado "Propuesto" y hay que actualizarlas cuando se ratifiquen.

El comando de Spec Kit pide quitar el comentario del informe de impacto (el bloque `<!-- Sync Impact Report -->` del inicio) antes de hacer commit. No hice commit. Mensaje sugerido:

```
docs(speckit): adopta constitución v1.0.0 del proyecto
```

Según `AGENTS.md` §5, esta iteración con IA debe quedar registrada en la bitácora de DON (K2-06). Si quieres, la agrego.

**Herramientas usadas:**

- `Skill`: speckit-constitution
- `Read`: .specify\memory\constitution.md
- `Glob`: docs/architecture/**/*.md
- `Read`: docs\architecture\adr\ADR-001.md
- `Read`: docs\architecture\adr\ADR-002.md
- `Read`: docs\architecture\adr\ADR-003.md
- `Read`: docs\architecture\adr\ADR-005.md
- `Read`: docs\architecture\contratos-frontera.md
- `Glob`: .specify/{extensions.yml,scripts/**/resolve-template*}
- `Grep`: ^#+
- `Bash`: Resolve template and inspect stack/skills files
- `Read`: docs\plan\plan-entrega-2.md
- `Read`: docs\plan\propuesta.md
- `Grep`: ESC-[A-Z]+-\d+
- `Grep`: json|request_id|requestId
- `Write`: [REDACTADO]\.claude\plans\pasted-content-id-7cc7-speckit-constitu-reactive-spring.md
- `ExitPlanMode`
- `Bash`: Write approved constitution draft and verify
- `Write`: .specify\memory\constitution.md
- `Grep`: \[[A-Z_]+\]
