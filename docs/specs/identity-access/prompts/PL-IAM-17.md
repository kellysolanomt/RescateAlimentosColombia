# PL-IAM-17 — Sincronización de develop con IAM

Fecha: 2026-12-07 · Yeiner · Codex · GPT-6 (variante no expuesta).

Solicitud literal: «actualiza repositorio antes de continuar».

Reformulación operativa del asistente: descargar referencias e incorporar develop preservando el código IAM, la Skill y archivos locales ajenos al cambio. Base IAM b479acd; develop remoto avanzó de ba424fc a b9730b1 tras merge del PR #12 de CUM.

Se integró origin/develop en feature/identity-access-e2. Conflictos solo en pyproject.toml y uv.lock: se conservaron pwdlib/PyJWT/pytest-bdd de IAM y google-genai de CUM; se regeneró el lock con uv sin solicitar actualización global de paquetes. skills/revision-humana.md combinó las entradas IAM/CUM/DON/SHA automáticamente; se verificó su presencia. Sin modificar el código de otros contextos.

Validación del estado combinado: `uv sync --frozen --all-groups` en Linux, seguido de `pytest --strict-markers -q -p no:cacheprovider --tb=short` con PostgreSQL 16: **215 passed**, sin omisiones. Ruff check/format correctos; hexagonal-guard 0 violaciones y 4 avisos: dos previos de base común y dos SQL de CUM que interpolan únicamente la constante _COLUMNAS (revisados).

La sincronización no activa Actor real de IAM ni resuelve suspensión o contratos pendientes. No mide NFR ni prueba Gemini con clave real. El archivo local no versionado docs/plan/plan-yeiner-e1.md se conserva fuera del commit. La rama ADR del PR #13 se descargó como referencia; no se integra un PR abierto en lugar de develop.
