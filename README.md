# RescateAlimentos Colombia

Plataforma web para redistribuir excedentes alimentarios entre donantes y organizaciones sociales verificadas, con reservas, coordinación logística y trazabilidad.

Proyecto final de *Fundamentos de Ingeniería de Software asistida por IA*, Universidad Nacional de Colombia, 2026-II.

**Equipo:** Yeiner, Kelly, Jose y David (nombres completos y correos en el informe).

## Estado

- **Entrega 1** (30-nov): especificación (DDD, SDD, BDD, RTM, bitácora de prompts y Skills). Tag `v0.1.0`.
- **Entrega 2** (7-dic, en curso): arquitectura y prototipo funcional. Rama `entregable-2` y tag `v0.2.0` al cierre. Plan en `docs/plan/plan-entrega-2.md`.

## Levantar el proyecto desde cero

Requisitos: Docker con Docker Compose. Para desarrollar y correr las pruebas fuera de Docker, [uv](https://docs.astral.sh/uv/) (instala Python 3.12 si hace falta).

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000. La documentación interactiva está en http://localhost:8000/docs.
- `GET /salud`: el proceso responde. `GET /salud/lista`: la base de datos responde (503 si no).
- Al arrancar, el contenedor aplica las migraciones de cada esquema (`shared`, `iam`, `don`, `res`, `cum`).
- Con `AUTENTICACION=fake` (por defecto), el actor se envía en las cabeceras `X-Actor-Usuario`, `X-Actor-Organizacion` y `X-Actor-Perfil` (`DONANTE`, `RECEPTORA` o `ADMINISTRADOR`). El entorno `local` incluye el lote de prueba `lote-demo-1` (40 unidades de pan).
- Cada respuesta trae `X-Request-ID`, y los logs JSON de la API llevan ese mismo `requestId`.

## Pruebas

```bash
uv sync                      # instala dependencias y el proyecto
uv run pytest                # pruebas sin base de datos (las de PostgreSQL se omiten)
uv run ruff check src tests  # estilo
```

Con PostgreSQL (pruebas `@pytest.mark.integracion`):

```bash
docker compose up -d db
DATABASE_URL=postgresql+psycopg://rescate:rescate@localhost:5432/rescate uv run pytest
```

## Dónde está cada cosa

| Ruta | Contenido |
|---|---|
| `AGENTS.md` | Convenciones del proyecto y reglas para asistentes de IA |
| `docs/plan/` | Propuesta, plan general, planes por entrega y responsabilidades |
| `docs/research/` | Problema en Colombia, soluciones existentes y normativa |
| `docs/architecture/` | Diagramas C4, contratos entre contextos (`contratos-frontera.md`), ADR y OpenAPI |
| `docs/specs/` | Especificaciones por Bounded Context, RTM y bitácora de prompts |
| `src/rescate/` | Código: `shared/` (base común y contratos) y un paquete por contexto |
| `tests/` | Pruebas automáticas |
| `skills/` | Skills de E2 (arquitectura y programación) y registro de revisión humana |
| `.opencode/skills/` | Skills de E1 (especificación) |
