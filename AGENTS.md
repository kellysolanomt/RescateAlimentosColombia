# AGENTS.md — RescateAlimentos Colombia

Manual operativo para asistentes de IA que trabajen en este repositorio. Léelo completo antes de modificar cualquier archivo.

## 1. Qué es este proyecto

Proyecto final de *Fundamentos de Ingeniería de Software asistida por IA* (UNAL, 2026-II). Plataforma web gratuita que conecta **donantes** de excedentes alimentarios (panaderías, supermercados, productores) con **organizaciones receptoras verificadas** (fundaciones, comedores, bancos de alimentos): publicar, reservar (incluso parcialmente), recoger, entregar y confirmar, con inventario y trazabilidad de cada operación. Piloto conceptual: Funza, Mosquera y Madrid (Cundinamarca).

- Contexto y alcance: `docs/plan/propuesta.md`
- Plan general y por entrega: `docs/plan/plan-general.md`, `docs/plan/plan-entrega-1.md`, `docs/plan/plan-entrega-2.md`
- Responsables: `docs/plan/responsabilidades.md`
- El enunciado y el informe de cada entrega son material del curso y no se versionan aquí: este repositorio contiene solo la solución.

**Fase actual: Entrega 2 (arquitectura y prototipo).** Se implementa cada contexto a partir de sus specs de E1, sobre la base común de `src/rescate/shared/` (Fase 0). **Todo el código y la configuración los genera la IA bajo revisión del equipo; nadie escribe código a mano** (ver §8). Las specs de E1 siguen siendo la fuente de las reglas: si el código obliga a cambiarlas, se actualizan en el mismo cambio.

## 2. Estructura del repositorio

```text
AGENTS.md                      # este archivo
README.md
docs/
  plan/                        # propuesta, planes y responsabilidades
  research/                    # problema en Colombia, competidores, normativa (con fuentes)
  architecture/                # arquitectura, ADRs, contratos entre contextos
  specs/
    identity-access/           # IAM — Yeiner
    donations-inventory/       # DON — Kelly
    reservations-logistics/    # RES — Jose
    compliance-traceability/   # CUM — David
    rtm.csv                    # RTM consolidada
    prompt-logbook.md          # bitácora consolidada + configuración de Skills
.specify/                      # Spec Kit: plantillas, scripts y memory/constitution.md (constitución)
specs/                         # Spec Kit E2: número fijo 001 IAM, 002 DON, 003 RES, 004 CUM (p. ej. 004-compliance-traceability/)
.opencode/commands/            # comandos /speckit.* para OpenCode
.claude/skills/                # los mismos comandos como skills para Claude Code (/speckit-*)
.opencode/skills/              # Skills de E1: domain-modeler, spec-writer, bdd-validator, rtm-auditor
skills/                        # Skills de E2 (arquitectura/programación) + revision-humana.md
src/rescate/
  main.py                      # composición: descubre rescate.<contexto>.composicion
  shared/                      # Fase 0: config, logs, errores, unidad de trabajo, outbox, migraciones
    contratos/                 # contratos de frontera: autorizacion, inventario, eventos
    fakes.py                   # dobles en memoria de los contratos
  identity_access/             # IAM — Yeiner   ┐ cada uno: domain/ application/ adapters/
  donations_inventory/         # DON — Kelly    │ (api, persistence/migraciones) y composicion.py
  reservations_logistics/      # RES — Jose     │
  compliance_traceability/     # CUM — David    ┘
tests/                         # shared/ y una carpeta por contexto
docker-compose.yml, Dockerfile, .env.example, pyproject.toml, uv.lock
```

Cada carpeta de contexto contiene `domain.md`, `requirements.md`, `scenarios.feature`, diagramas `*.mmd`, `traceability.csv` y `prompt-logbook.md` (ver el README de cada carpeta).

**Spec Kit (E2):** cada contexto pasa por `specify → clarify → plan → tasks → analyze → implement`, con OpenCode (`/speckit.specify`) o Claude Code (`/speckit-specify`); los dos comparten `.specify/memory/constitution.md`. El número de carpeta es fijo por contexto para no chocar en paralelo: IAM `001`, DON `002`, RES `003`, CUM `004` (p. ej. `specs/003-reservations-logistics/`). `spec.md` referencia los IDs de `docs/specs/<contexto>/` (`RF-…`, `RN-…`, escenarios) en lugar de copiarlos. Lo que se generó antes de tener spec (Fase 0, primera versión de RES) se marca como especificación posterior al código. Spec Kit no crea ramas: se sigue trabajando en `feature/*`.

**Propiedad:** cada integrante es dueño de su carpeta de contexto. No edites la carpeta de otro contexto sin que su dueño lo pida; si un cambio te obliga a tocarla, propónlo como nota o PR aparte. Los archivos consolidados (`rtm.csv`, `prompt-logbook.md`) se editan solo por quien los consolida según `docs/plan/plan-entrega-1.md`.

## 3. Lenguaje ubicuo base

Usa estos términos con este significado exacto, en español, en specs, Gherkin y diagramas. Si necesitas un término nuevo, agrégalo al `domain.md` de su contexto antes de usarlo.

| Término | Significado |
|---|---|
| Donante | Establecimiento que publica excedentes aptos para consumo. |
| Organización receptora | Fundación, comedor o banco de alimentos verificado que reserva y recibe. |
| Transportador | Actor registrado que recoge y entrega cuando la receptora no recoge directamente. **Fuera del MVP**: no se especifica en E1 salvo como requisito `Posterior`. |
| Administrador | Verifica organizaciones, gestiona novedades y audita. |
| Donación | Publicación de un donante; agrupa uno o más lotes. |
| Lote | Cantidad homogénea de un alimento con categoría, unidad, plazo de aprovechamiento y condiciones de conservación. |
| Reserva | Compromiso de una receptora sobre una cantidad de un lote; puede ser parcial y expira. |
| Recolección / Entrega | Paso del lote del donante al transportador o receptora / de este a la receptora, confirmados con código único. |
| Novedad | Diferencia o incidente registrado (faltante, daño, retraso). |

## 4. Convenciones de especificación

**Identificadores** (códigos de contexto: `IAM`, `DON`, `RES`, `CUM`):

| Artefacto | Formato | Ejemplo |
|---|---|---|
| Requisito funcional | `RF-<CTX>-NN` | `RF-RES-03` |
| Requisito no funcional | `NFR-<CTX>-NN` | `NFR-RES-01` |
| Regla de negocio | `RN-NN` (globales, numeración de `propuesta.md`) | `RN-02` |
| Entrada de bitácora | `PL-<CTX>-NN` | `PL-CUM-02` |
| Decisión de arquitectura | `ADR-NNN` | `ADR-001` |

**Requisitos (SDD):** cada RF/NFR tiene enunciado, justificación, reglas de negocio relacionadas, prioridad (`MVP` o `Posterior`) y criterios de aceptación que remiten a escenarios Gherkin concretos. Nada de "rápido", "seguro" o "escalable" sin número.

**NFRs:** siempre cuantitativos: latencia P95 y P99 en ms, throughput en RPS, disponibilidad en %, tolerancia a fallos (qué falla, qué se degrada, en cuánto se recupera). Indica carga, entorno y método de medición. Son **objetivos**, nunca resultados medidos: no inventes mediciones.

**Gherkin:** archivos `.feature` en español (`# language: es`, `Característica`, `Escenario`, `Dado`, `Cuando`, `Entonces`). Cada escenario lleva la etiqueta de su requisito (`@RF-DON-02`) y, si aplica, de su regla (`@RN-02`). Datos concretos y verificables (cantidades, fechas, estados), un comportamiento por escenario, e incluye casos negativos y de borde (concurrencia, expiración, confirmación duplicada).

**RTM:** columnas fijas de `docs/specs/rtm.csv`. Todo RF/NFR aparece en la RTM con al menos un escenario; todo escenario apunta a un requisito existente. No dejes IDs huérfanos.

**Diagramas:** fuentes Mermaid (`.mmd`) versionadas; nada de imágenes sin fuente.

## 5. Reglas para asistentes de IA

1. **No inventes hechos.** Cifras, normas (leyes, resoluciones INVIMA, decretos) y competidores deben llevar fuente verificable con URL y fecha de consulta en `docs/research/`. Si no pudiste verificarlo, márcalo como `[POR VERIFICAR]`.
2. **"No se encontró equivalente" no es lo mismo que "no existe".** La originalidad se argumenta con la comparación documentada de alternativas, no por afirmación.
3. **No cierres decisiones abiertas del equipo.** Las ya cerradas están en `docs/plan/ajustes-2026-11-29.md` (stack, IA en ejecución, grupo 2, MVP). Si las necesitas, deja `[PENDIENTE: …]` y avisa.
4. **Cambios incrementales:** al modificar el dominio o una regla, identifica qué requisitos, escenarios y filas de RTM se ven afectados y actualízalos en el mismo cambio, o lista lo que falta. Para eso están las Skills de `.opencode/skills/`.
5. **Registra el uso de IA:** toda iteración relevante (extracción de reglas, modelado, redacción de specs) va a la bitácora del contexto con la plantilla de `docs/specs/prompt-logbook.md`, incluyendo lo que falló y cómo se corrigió.
6. **La IA del producto es complementaria:** nunca certifica inocuidad ni aprueba donaciones; su indisponibilidad no bloquea el flujo manual (RN-09).
7. **Sin marcas de autoría de IA** en commits, archivos ni PRs (sin `Co-Authored-By` de asistentes ni "Generated with…"). La entrega es académica y se presenta a nombre del equipo.

## 6. Git

- Ramas: en E1, `feature/*` → `main` por PR. En E2, `feature/*` sale de `develop` y vuelve a `develop` por PR; `entregable-2` se crea desde el commit de `develop` que pase la prueba de punta a punta (plan de E2).
- Revisión cruzada antes de merge: Yeiner → Kelly → Jose → David → Yeiner (autor → revisor).
- Commits pequeños, en español, en imperativo y con prefijo de contexto cuando aplique: `docs(res): agrega escenarios de concurrencia en reservas`.
- E1 se marcó con el tag `v0.1.0` sobre `main`; E2 se marca con `v0.2.0` sobre `entregable-2`. No muevas tags publicados sin acuerdo del equipo.

## 7. Checklist antes de dar algo por terminado

- [ ] IDs consistentes entre `requirements.md`, `.feature` y `traceability.csv`.
- [ ] NFRs con P95/P99, RPS, disponibilidad y tolerancia a fallos.
- [ ] Términos del lenguaje ubicuo usados tal cual.
- [ ] Fuentes con URL y fecha para todo dato externo.
- [ ] Entrada en la bitácora del contexto si intervino IA.

## 8. Convenciones de código (E2)

- **Capas (ADR-001):** `domain/` no importa FastAPI, SQLAlchemy ni el SDK de IA; `application/` orquesta casos de uso con puertos; `adapters/` contiene HTTP, persistencia e IA. Un contexto nunca importa el interior de otro: solo `rescate.shared.contratos`.
- **Conexión del contexto:** `src/rescate/<contexto>/composicion.py` con `proveer(deps)` (opcional) y `registrar(app, deps)`. No se edita `main.py` ni `shared/` para agregar un contexto. Ver `docs/architecture/contratos-frontera.md` §4.
- **Transacciones:** una unidad de trabajo por caso de uso (`with deps.unidad_de_trabajo() as uow:`). Los adaptadores de persistencia escriben con `uow.conexion` y los eventos se registran con `uow.registrar_evento(...)`, en la misma transacción.
- **Errores:** el dominio y la aplicación lanzan subclases de `shared.errores` (`DatosInvalidos`, `NoAutorizado`, `NoEncontrado`, `Conflicto`, `NoDisponible`) con un `codigo` estable en snake_case. No se lanza `HTTPException` desde el dominio.
- **Logs (ADR-007):** `logging.getLogger(__name__)`, mensaje corto tipo suceso y datos en `extra`. El `requestId` se agrega solo. Nunca registrar contraseñas, tokens ni códigos de recogida.
- **Eventos:** solo los del catálogo (`shared/contratos/eventos.py`); un evento nuevo o un campo obligatorio nuevo va por PR a `shared/`.
- **Persistencia:** migraciones SQL en `adapters/persistence/migraciones/NNN_nombre.sql`, con tablas calificadas por el esquema del contexto (`iam`, `don`, `res`, `cum`). Sin llaves foráneas hacia otros esquemas. Un archivo aplicado no se edita.
- **Cantidades y dinero:** `Decimal`, nunca `float`, también en las respuestas JSON.
- **Pruebas:** `uv run pytest` sin base de datos; las de PostgreSQL llevan `@pytest.mark.integracion` y usan `DATABASE_URL`. Cada RF del MVP incluido en la entrega tiene al menos una prueba que remite a su escenario (`@RF-…`).
- **100 % IA y revisión humana:** cada error que la IA cometa y el equipo detecte (API inventada, regla rota, prueba que no prueba nada) se registra en `skills/revision-humana.md` con su corrección. Las limitaciones se anotan mientras se trabaja.
- **Antes de un PR:** `uv run ruff check src tests`, `uv run ruff format --check src tests`, `uv run pytest` y `python skills/hexagonal-guard/scripts/hexagonal_guard.py` (0 violaciones; los avisos se revisan a mano). Lo exige la constitución (`.specify/memory/constitution.md`, principio II).
