# Violaciones reales en el código del equipo

Ejecución del 6-dic-2026 sobre copias extraídas con `git archive`. Ninguna rama se modificó.

```text
git fetch --all
git archive <rama> src | tar -x -C <scratchpad>/<rama>
python skills/hexagonal-guard/scripts/hexagonal_guard.py --raiz <scratchpad>/<rama>
```

| Rama | Commit | Código de contexto revisado | Violaciones | Avisos | Salida |
|---|---|---|---|---|---|
| `origin/develop` | `e86dd90` | solo `shared/` (Fase 0, PR #9) | 2 | 1 | 1 |
| `origin/feature/reservations-logistics-e2` | `28d96be` | RES: `domain`, `application`, `adapters` (API y persistencia), `composicion.py`, `001_reservas.sql` | 2 (heredadas de `shared`) | 1 | 1 |
| `origin/feature/donations-inventory-e2` | `a45215b` | DON todavía sin código | 2 (heredadas de `shared`) | 1 | 1 |
| IAM y CUM | — | no tienen rama E2 en el remoto a la fecha (`feature/identity-access` y `feature/compliance-traceability` son de E1, solo documentación) | — | — | — |

## Salida antes de la corrección (idéntica en las tres ramas; versión del script del commit `d50a41f`)

```text
AVISO-IMPORT-DINAMICO  src/rescate/main.py:48  import con nombre calculado; revisar a mano
R7-TRANSITIVO  src/rescate/shared/contratos/inventario.py:18  llega a sqlalchemy: rescate.shared.contratos.inventario -> rescate.shared.uow -> sqlalchemy (conocida: ADR-001 regla 7 [PENDIENTE])
R7-TRANSITIVO  src/rescate/shared/uow.py:22  llega a sqlalchemy: rescate.shared.uow -> sqlalchemy (conocida: ADR-001 regla 7 [PENDIENTE])
Violaciones: 2 · Avisos: 1
```

## Lectura

1. **`R7-TRANSITIVO` en `shared/contratos/inventario.py` y `shared/uow.py`: violación real.** El código de la Fase 0, generado con IA, define el puerto `UnidadDeTrabajo` en un módulo que importa SQLAlchemy al cargarse, y el contrato `GestionInventario` lo importa. Por eso cualquier capa de aplicación que use el contrato de inventario o la unidad de trabajo, como permite ADR-001 regla 2, arrastra el framework. Ruff TID251 no lo detecta, porque revisa cada archivo por separado (ver `SKILL.md`). Hoy RES no lo sufre porque su `application/service.py` declara su propio `Protocol Transaccion` y no importa `uow`. DON sí lo sufrirá cuando implemente el compromiso de inventario. El hallazgo ya figura como `[PENDIENTE]` en ADR-001 regla 7, y el script lo sigue contando hasta que se corrija. **Se entrega a David** (dueño de `shared/`) como propuesta RH-SHA-02, para corregirlo por PR: mover el protocolo a un módulo sin frameworks y dejar `conexion` con un tipo propio.
2. **`AVISO-IMPORT-DINAMICO` en `main.py:48`**: es la excepción prevista en ADR-001 regla 5. `main.py` descubre `rescate.<contexto>.composicion` con `importlib`. Revisado a mano: solo importa módulos `composicion` de contextos.
3. **RES sin violaciones propias.** `domain/reserva.py` solo usa la biblioteca estándar. `application/service.py` solo importa su dominio, `shared.contratos.autorizacion`, `errores` y `eventos`. Los adaptadores usan fastapi, pydantic y sqlalchemy, como permite la regla 3. `001_reservas.sql` y el SQL de `adapters/persistence/reservas.py` solo usan `res.` Para la revisión semántica queda el `Protocol Transaccion` propio de RES: es válido, pero puede desalinearse de `UnidadDeTrabajo`.

## Falsos resultados del script durante la primera ejecución

La primera versión del script dio cinco `SQL-PY-AJENO` falsos en `reservations_logistics/adapters/persistence/reservas.py` (RES usando `res.reserva`, su propio esquema). La causa también producía un falso negativo silencioso. Al leer `ESQUEMAS` de `shared/migraciones.py`, el script juntaba las partes de la ruta con `ast.walk`, que recorre en anchura, y armaba las rutas al revés (`migraciones/persistence/adapters/<ctx>`). Así, ningún `.sql` de contexto se revisaba y ningún contexto tenía esquema propio. Se corrigió ordenando las constantes por su posición en el código. La tabla de arriba es posterior a la corrección. Registro en PL-DON-12.

## Después de la corrección (RH-SHA-02, PR #11)

David movió el protocolo `UnidadDeTrabajo` a `shared/contratos/unidad_de_trabajo.py`, sin frameworks y con `Connection` solo bajo `TYPE_CHECKING`, y `shared/uow.py` quedó como implementación SQL que lo reexporta. Antes de aprobar el PR se verificó: sin conflictos con `develop`, `ruff` sin errores, 50 de 50 pruebas con PostgreSQL (pgvector pg16, base desechable) y la prueba nueva `test_contratos_sin_frameworks.py` falla si se restaura el import anterior.

En consecuencia, el script se ajustó: `shared.uow` dejó de ser un puerto permitido para `application/` (importarlo ahora es `R2-APLICACION` e indica dónde está el puerto), y un `TYPE_CHECKING` de terceros en un puerto se muestra como aviso para que la excepción aceptada en ADR-001 r7 quede visible.

| Rama | Commit | Violaciones | Avisos | Salida |
|---|---|---|---|---|
| `origin/develop` (incluye #11 y RES, #8) | `0e5050e` | 0 | 2 | 0 |
| `origin/develop` antes de #11 (control de regresión) | `e86dd90` | 1 | 1 | 1 |

```text
# develop 0e5050e
AVISO-IMPORT-DINAMICO  src/rescate/main.py:48  import con nombre calculado; revisar a mano
AVISO-TYPE-CHECKING  src/rescate/shared/contratos/unidad_de_trabajo.py:19  puerto anota con sqlalchemy solo para tipos
Violaciones: 0 · Avisos: 2

# develop e86dd90 (antes de #11), con el script ajustado
AVISO-IMPORT-DINAMICO  src/rescate/main.py:48  import con nombre calculado; revisar a mano
R7-TRANSITIVO  src/rescate/shared/contratos/inventario.py:18  llega a sqlalchemy: rescate.shared.contratos.inventario -> rescate.shared.uow -> sqlalchemy
Violaciones: 1 · Avisos: 1
```

El aviso de `unidad_de_trabajo.py:19` es la excepción aceptada en ADR-001 r7. Con el código de RES ya en `develop`, el script no encuentra violaciones de capas, de contextos ni de SQL en RES. El control sobre `e86dd90` muestra que el script ajustado sigue detectando el problema si vuelve a aparecer.
