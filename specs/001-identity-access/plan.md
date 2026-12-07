# Implementation Plan: IAM E2

**Branch**: feature/identity-access-e2 | **Date**: 2026-12-06 | **Spec**: [spec.md](./spec.md)

## Summary
Implementar cinco RF MVP desde E1, sin importar contextos ajenos. Diseño preliminar: las aclaraciones de membresías y suspensión siguen abiertas; no se declara lista toda la implementación.

## Technical Context
- Language/Version: Python 3.12, conforme a pyproject.toml.
- Primary Dependencies: FastAPI, SQLAlchemy y psycopg existentes; pwdlib/Argon2 y PyJWT verificados para el primer incremento en research.md.
- Storage: PostgreSQL, esquema iam; memoria solo para pruebas.
- Testing: pytest; pytest-bdd necesita dependencia revisada. PostgreSQL con marca integracion.
- Target Platform: Docker Compose del proyecto.
- Project Type: contexto del monolito modular.
- Performance Goals: NFR-IAM-01/02 de E1, sin mediciones todavía.
- Constraints: sesión absoluta de 30 minutos, revocación inmediata y estado actual por petición.
- Scale/Scope: 30 escenarios funcionales MVP, cinco NFR y dos Posterior excluidos del MVP.

## Constitution Check
I: spec previa al código; clarify pendiente y después tasks/analyze. II: domain puro, application con puertos, adaptadores HTTP/SQL/seguridad. III: solo tablas iam, sin joins ni FK cruzadas. IV: preservar PuertoAutorizacion y eventos, conectar por composicion.py. V: IAM no aprueba con IA. VI: Ruff/pytest/guard y pruebas SQL planificados, no ejecutados aquí. VII: registro PL-IAM-08 sin inventar revisión humana.

Gate posterior: bibliotecas resueltas para cuenta/sesiones. El resto sigue condicionado a aclaraciones. Este diseño no declara completadas todas las fases de Spec Kit.

## Project Structure
Documentación: research.md, data-model.md, contracts/http.md, quickstart.md, verification-sequence.mmd y ADR-006 propuesta. Código previsto: src/rescate/identity_access con domain, application, adapters/api, adapters/persistence, adapters/security y composicion.py. Pruebas propias en tests/identity_access. tasks.md se genera después de aclarar los caminos afectados.

## Complexity Tracking
Sin excepciones de arquitectura. Consultar sesión y permisos añade coste deliberado para revocación inmediata; se medirá contra NFR-IAM-01.
