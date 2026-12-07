# Ejecución real de spec-to-tests en IAM

Fecha: 2026-12-07. Base: 8437089, feature/identity-access-e2. Responsable: Yeiner. Codex, GPT-6 (variante no expuesta). Ejecución por el mismo asistente que generó la Skill; revisión independiente de Kelly pendiente. No se usaron subagentes ni se modificaron contextos ajenos.

## Solicitud y selección

Entrada literal: «sigue, sin pedirme permisos con la skill».

Reformulación operativa del asistente: crear la Skill de E2 y convertir escenarios existentes en pruebas pytest-bdd, conservando IDs, sin copiar una feature simplificada ni atribuir cobertura total al subconjunto. Fuente: docs/specs/identity-access/scenarios.feature, sin cambios de negocio en este incremento.

| RF MVP | Escenario original enlazado | Observación ejecutada |
|---|---|---|
| RF-IAM-01 | ESC-IAM-01 | Solicitud Pendiente sin membresía, permiso de publicación ni rol global |
| RF-IAM-02 | ESC-IAM-07 | Reloj inyectado en límite exacto: DELETE protegido responde HTTP 401 y no revoca sesión |
| RF-IAM-03 | ESC-IAM-11 | Puerto real permite organización/acción correctas; inventario sintético y asignaciones intactos |
| RF-IAM-04 | ESC-IAM-17 | Caso de uso real rechaza falta de logística, sin cambiar organización, decisión ni outbox |
| RF-IAM-05 | ESC-IAM-29 | Suspensión confirmada por servicio real, sesión previa válida y nueva publicación denegada |

41 escenarios declarados; 5 enlazados, recolectados y ejecutados por pytest-bdd. Los otros 36 no están enlazados aquí. Cubrir cinco RF con cinco ejemplos no acredita todas sus condiciones, los NFR ni los requisitos Posterior. Las pruebas pytest anteriores conservan su utilidad, pero sus nombres ESC no se contabilizan como bindings BDD.

## Iteraciones observadas

1. Dependencia explícita pytest-bdd >=9,<10; lock fija 9.0.1. API consultada en [documentación oficial](https://pytest-bdd.readthedocs.io/en/stable/) y [repositorio oficial](https://github.com/pytest-dev/pytest-bdd), consulta 2026-12-07. Se verificó en ejecución la feature española y el hook de etiquetas.
2. Bindings primero, sin pasos: `pytest tests/identity_access/bdd --strict-markers -q -p no:cacheprovider --tb=short` devuelve **5 failed**, todos StepDefinitionNotFoundError en el Dado inicial. Esto acredita secuencia de generación, no cinco defectos del producto.
3. Pasos con cuentas/sesiones reales, repositorios en memoria, servicio administrativo y autorización real; TestClient para el código HTTP especificado. Resultado: **5 passed**. Se reforzaron aserciones de inventario y outbox, sin modificar la especificación.
4. Sensibilidad: `python skills/spec-to-tests/scripts/check_iam_mutation.py`. Copia temporal con expiración esperada 15:29:59 en vez de 15:30:00. Resultado interno: **1 failed, 4 deselected**, por AssertionError en comparación de instante; helper termina 0 al comprobar esa detección. La copia se elimina; la feature versionada no se modifica. Defecto deliberadamente sembrado, no error real de la IA ni revisión humana.
5. Reejecución original y regresión: `pytest --strict-markers -q -p no:cacheprovider --tb=short`, PostgreSQL 16 en contenedor Linux: **156 passed**, sin omisiones, un aviso existente TestClient/httpx. Son 151 pruebas previas más 5 BDD, no 156 escenarios Gherkin.

## Comprobaciones y límites

- Validador de skill-creator: Skill is valid. Solo valida estructura, no calidad semántica.
- Ruff check src/tests/script y format --check correctos. Hexagonal-guard: 0 violaciones, 2 avisos previos (descubrimiento dinámico main.py y anotación TYPE_CHECKING del puerto UoW), revisados.
- Tags originales RF/RN/ESC se conservan en la fuente y en user_properties de colección; marcas pytest normalizadas con guion bajo, sin advertencias de marcas desconocidas bajo --strict-markers.
- Fixtures BDD en memoria no acreditan restricciones/atomicidad SQL ni pruebas DON→RES→CUM. La suite completa conserva pruebas separadas con PostgreSQL.
- Sin NFR medidos, sin ampliación de permisos ni resolución de suspensión en operaciones existentes. No cerrar TODO de la constitución compartida; su responsable debe reflejar la adopción de pytest-bdd.
- RTM local sin nuevos IDs en este incremento. Consolidada conserva los dos avisos previamente detectados para RF-IAM-01; actualiza su responsable.
