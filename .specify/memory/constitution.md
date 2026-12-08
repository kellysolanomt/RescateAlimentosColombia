<!--
Sync Impact Report
- Versión: 1.0.0 → 1.1.0 (MINOR: acota un DEBE del principio I y agrega la obligación de declarar fuera de alcance)
- Principio I: "cada RF `MVP` tiene al menos una prueba" se precisa como "cada RF `MVP` incluido
  en la entrega"; los RF `MVP` que el plan deja para otra entrega se declaran fuera de alcance en
  la spec. Origen: `/speckit-analyze` de 004 (CUM: RF-CUM-03 y RF-CUM-06 van a E3).
- Principios añadidos o eliminados: ninguno
- Plantillas dependientes: no se modifican
- TODO resueltos: TODO(ADR_004) y TODO(ADR_007), con ADR-004 y ADR-007 ya en el repositorio
- TODO diferidos: TODO(PYTEST_BDD), TODO(ESTADO_ADR)
-->
# Constitución de RescateAlimentos Colombia

UNAL · Fundamentos de Ingeniería de Software asistida por IA, 2026-II · Grupo 2.
Adopta decisiones ya justificadas; el detalle vive en las fuentes enlazadas, no aquí.

## Core Principles

### I. Especificación primero y trazable
- Cada contexto DEBE recorrer `specify → clarify → plan → tasks → analyze → implement` en una
  carpeta con número fijo (001 IAM, 002 DON, 003 RES, 004 CUM), p. ej.
  `specs/004-compliance-traceability`.
- `spec.md` DEBE referenciar los IDs de E1 (`RF-`, `NFR-`, `RN-`, `ESC-`) de
  `docs/specs/<contexto>/` en lugar de copiarlos; si el código obliga a cambiar una regla, la
  spec de E1 se actualiza en el mismo cambio.
- Las pruebas BDD DEBEN conservar la etiqueta `@RF-…` del escenario; cada RF `MVP` incluido en
  la entrega tiene al menos una prueba. Un RF `MVP` que el plan deja para otra entrega se declara
  fuera de alcance en la `spec.md` de esa entrega.
- Lo generado antes de tener spec (Fase 0, primera versión de RES) DEBE marcarse como
  especificación posterior al código.

Fuente: `AGENTS.md` §2, §4 y §8; `docs/plan/plan-entrega-2.md` ("Flujo SDD con Spec Kit").

### II. Monolito modular hexagonal
- Un paquete por contexto con `domain/`, `application/` y `adapters/`; se aplican las siete
  reglas de dependencia de ADR-001 §4 (dominio sin frameworks, ningún contexto importa
  `rescate.<otro_ctx>`, `shared/` no importa contextos salvo el descubrimiento de `main.py`).
- Un contexto se conecta solo con `composicion.py` (`proveer`, `registrar`); no se edita
  `main.py` ni `shared/` para agregarlo.
- La Skill `skills/hexagonal-guard` DEBE pasar antes de cada PR
  (`python skills/hexagonal-guard/scripts/hexagonal_guard.py`: 0 violaciones; los avisos se
  revisan a mano), junto con Ruff y pytest.

Fuente: [ADR-001](../../docs/architecture/adr/ADR-001.md); contratos-frontera §4; `AGENTS.md` §8
("Antes de un PR").

### III. Datos por contexto
- Una instancia PostgreSQL, un esquema por contexto (`iam`, `don`, `res`, `cum`) y `shared`
  solo para el outbox.
- Prohibido: llaves foráneas, joins, vistas o lecturas entre esquemas de contextos distintos;
  un dato ajeno se referencia por identificador y se valida por el puerto de su dueño.
- Migraciones propias en `adapters/persistence/migraciones/NNN_nombre.sql`, con tablas
  calificadas por esquema; solo tocan su esquema y no se editan una vez aplicadas.

Fuente: [ADR-002](../../docs/architecture/adr/ADR-002.md) §4 (reglas 1–4; la regla 5 sigue
`[PENDIENTE]` allí).

### IV. Contratos de frontera estables
- Los contextos solo se comunican por `rescate.shared.contratos` (puertos en proceso) y por
  eventos del catálogo registrados con `uow.registrar_evento` en la misma transacción (outbox).
- Una unidad de trabajo por caso de uso; los puertos transaccionales reciben la `uow` de quien
  llama.
- Un cambio de contrato (nombre, firma, evento o campo obligatorio) DEBE ir por PR a `shared/`
  con revisión de quien lo implementa y de quien lo consume.
- Los consumidores DEBEN deduplicar por `idEvento`; los eventos nunca llevan códigos de recogida,
  contraseñas ni tokens.

Fuente: [ADR-003](../../docs/architecture/adr/ADR-003.md);
[contratos de frontera](../../docs/architecture/contratos-frontera.md).

### V. IA complementaria
- La IA en ejecución vive solo en un adaptador de CUM detrás del puerto de prevalidación, con
  timeout y fallback a reglas deterministas.
- La IA NUNCA certifica inocuidad ni aprueba donaciones; su indisponibilidad no bloquea el flujo
  manual autorizado.
- `domain/` y `application/` no importan el SDK de IA.

Fuente: RN-09 y RN-12 (`docs/plan/propuesta.md` §6–7); ADR-001 §3;
[ADR-004](../../docs/architecture/adr/ADR-004.md).

### VI. Calidad y operación verificables
- Pruebas con pytest; las de PostgreSQL llevan `@pytest.mark.integracion`. Antes de cada PR:
  `uv run ruff check src tests`, `uv run ruff format --check src tests` y `uv run pytest`.
- TODO(PYTEST_BDD): pytest-bdd no está aún en `pyproject.toml`; se adopta con la Skill
  `spec-to-tests`.
- Dominio y aplicación lanzan subclases de `shared.errores` con `codigo` estable en snake_case;
  la traducción a HTTP ocurre solo en el adaptador.
- Logs JSON con `requestId` por petición (`logging.getLogger(__name__)`, datos en `extra`); nunca
  se registran contraseñas, tokens ni códigos de recogida
  ([ADR-007](../../docs/architecture/adr/ADR-007.md)).
- Ante caída de PostgreSQL: 503 rápido, idempotencia por clave y reintentos del outbox con el
  mismo `idEvento` ([ADR-005](../../docs/architecture/adr/ADR-005.md)).
- Cantidades y dinero en `Decimal`, también en JSON.
- Los NFR son objetivos (P95/P99, RPS, disponibilidad); toda medición se reporta con su entorno y
  nunca se inventa.

Fuente: `AGENTS.md` §4 y §8; ADR-005.

### VII. Código 100 % generado con IA bajo revisión humana
- Nadie escribe código ni configuración a mano; si algo está mal se le pide a la IA que lo
  corrija.
- Cada error de la IA detectado por el equipo DEBE registrarse en `skills/revision-humana.md`
  como `RH-<CTX>-NN` (qué se pidió, qué falló, cómo se detectó, corrección y commit).
- Sin marcas de autoría de IA en commits, archivos ni PR.

Fuente: `AGENTS.md` §5 regla 7 y §8; `docs/plan/plan-entrega-2.md` ("Registro de revisión
humana").

## Restricciones técnicas

- Python 3.12 (`>=3.12,<3.13`) gestionado con `uv`; FastAPI, SQLAlchemy 2 y psycopg 3.
- PostgreSQL 16 con pgvector (imagen `pgvector/pgvector:pg16`); pgvector se reserva para el RAG
  de CUM (E3).
- Docker Compose para levantar el sistema completo.
- Fuente de verdad de versiones: `pyproject.toml`, `uv.lock` y `docker-compose.yml`; una
  dependencia nueva se agrega allí por PR.

## Flujo de trabajo

- Ramas `feature/*` salen de `develop` y vuelven por PR; `entregable-2` se crea desde el commit de
  `develop` que pase la prueba de punta a punta y se marca con `v0.2.0`.
- Revisión cruzada antes de merge: Yeiner → Kelly → Jose → David → Yeiner.
- Cada integrante es dueño de su contexto; no se edita la carpeta de otro sin que su dueño lo pida.
- Commits pequeños, en español, imperativo y con prefijo de contexto (`feat(don): …`).

Fuente: `AGENTS.md` §2 y §6.

## Governance

- Esta constitución prevalece sobre `plan.md` y `tasks.md`; `/speckit-analyze` trata un conflicto
  con ella como crítico. `AGENTS.md` es la guía operativa en ejecución.
- Se enmienda por PR revisada por el equipo, con versión semántica: MAJOR si elimina o redefine un
  principio, MINOR si agrega uno o amplía guías, PATCH si aclara redacción.
- Las ADR no se reescriben: una decisión cambia con una ADR nueva que reemplaza a la anterior.
- TODO(ESTADO_ADR): ADR-001, 002, 003, 004, 005 y 007 están en estado Propuesto; actualizar al ratificarse.

**Version**: 1.1.0 | **Ratified**: 2026-12-06 | **Last Amended**: 2026-12-07
