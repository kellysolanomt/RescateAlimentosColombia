# Sesión de DON: escenarios BDD con pytest-bdd (fase 10)

## Usuario (2026-12-08 03:57 UTC)

> [Texto pegado]
>
> /speckit-implement Implementa solo la Fase 10 de specs/002-donations-inventory/tasks.md (T073 a T077): escenarios BDD ejecutables con pytest-bdd para ESC-DON-01, 48, 08, 13, 14 y 18.
>
> Contexto:
> - Rama feature/donations-inventory-sdd. DON está implementado hasta el punto de parada 2; ver PL-DON-23 a PL-DON-26 en docs/specs/donations-inventory/prompt-logbook.md.
> - pytest-bdd ya está en pyproject.toml (lo agregó IAM en la PR #16). Sigue el patrón de tests/identity_access/bdd/conftest.py y test_iam_bdd.py.
> - Las pruebas actuales con docstring y tests/donations_inventory/test_trazabilidad.py se quedan: los escenarios BDD se agregan, no los reemplazan.
>
> Reglas:
> - Solo crea o edita archivos en tests/donations_inventory/bdd/, specs/002-donations-inventory/ y la documentación de DON. No edites src/, main.py, shared/ ni otros contextos. Si un paso necesita algo que DON no expone, detente y avísame.
> - Los pasos usan la aplicación de DON en memoria (ServicioPublicacion, ServicioInventario y los repositorios de tests/donations_inventory/conftest.py) con la hora controlada de los Antecedentes, "2026-12-01 10:00" en Colombia. Nada de SQL ni de otros contextos.
> - No cambies el texto de docs/specs/donations-inventory/scenarios.feature para que encaje con los pasos. Si un escenario no se puede ejecutar tal como está escrito, detente y explícamelo.
> - T075 es obligatoria: rompe a mano una regla por escenario, comprueba que su prueba falla y revierte. No hagas commit del cambio roto.
> - Al terminar: uv run ruff check src tests, uv run ruff format --check src tests, uv run pytest con y sin DATABASE_URL=postgresql+psycopg://rescate:rescate@localhost:5432/rescate (docker compose up -d db) y python skills/hexagonal-guard/scripts/hexagonal_guard.py con 0 violaciones. Las únicas fallas aceptables son las 3 de tests/reservations_logistics/test_composicion.py (T024, pendientes de Jose).
> - Para escribir archivos usa las herramientas de edición, no Set-Content de PowerShell (agrega BOM).
> - Commits en español, en imperativo y con prefijo test(don) o docs(don), sin Co-Authored-By ni marcas de IA. No hagas push.
> - Registra la entrada PL-DON-27 en la bitácora con lo que falló y cómo se corrigió, y marca T073 a T077 en tasks.md.
>
> [Fin del texto pegado]

## Claude

Leyendo los servicios de DON para escribir los pasos BDD.

Revisando la versión de pytest-bdd, las palabras clave de Gherkin en español y `FiltroCatalogo`.

Ahora escribo los archivos de la fase 10 (T073 y T074).

Las 6 pasan. Ahora T075: romper una regla por escenario y comprobar el rojo.

Las 6 mutaciones dan rojo y `src/` quedó revertido. Ahora T076 (research R6 y la convención de tasks.md).

Actualizo research R6, la convención de tasks.md, el árbol de plan.md y el quickstart.

Ahora T077: verificación completa.

Verificación OK: ruff limpio, guardia hexagonal con 0 violaciones, y las únicas fallas son las 3 conocidas de RES (2 sin BD, porque la de PostgreSQL se omite). Ahora la bitácora.

Hago dos commits (pruebas y documentación), sin marcas de IA, como pediste.

Terminé la fase 10 (T073 a T077). Los seis escenarios corren con pytest-bdd y pasan, y cada uno falla cuando se rompe la regla que comprueba. Hice dos commits en `feature/donations-inventory-sdd` y no hice push.

**Qué agregué** (en `tests/donations_inventory/bdd/`)
- `conftest.py` sigue el patrón de IAM: las etiquetas del `.feature` se convierten en marcas. Por ejemplo, `-m "RF_DON_02 and RN_07"` ejecuta solo ESC-DON-13.
- `test_don_bdd.py` tiene un `@scenario` por cada escenario (ESC-DON-01, 48, 08, 13, 14 y 18), junto con los pasos de los Antecedentes. Los pasos usan `ServicioPublicacion` y `ServicioInventario` sobre los repositorios en memoria, con la hora fija en "2026-12-01 10:00" de Colombia. No hay SQL ni otros contextos.
- No cambié `scenarios.feature` ni nada de `src/`.
- En ESC-DON-48, los IDs `L-30` a `L-32` se toman de la tabla del escenario y se le pasan al servicio con `generar_id`. Así no hubo que modificar el servicio.

**T075: cada prueba falla con su regla rota.** Cambié a mano una regla por escenario, comprobé que su prueba fallaba y revertí con `git checkout`. `src/` quedó sin cambios.

| Escenario | Regla rota |
|---|---|
| 01 | no se emite `LotePublicado` |
| 48 | se quita `fecha_limite_vencida` |
| 08 | el lote pasa a Agotado con 10 unidades disponibles |
| 13 | la clave no tiene en cuenta la cantidad |
| 14 | al liberar, el lote no vuelve a Publicado |
| 18 | la asignación no queda Consumida |

**Dos pasos que interpreté sin cambiar el texto del `.feature`.** Conviene que los revises:
- **"Condiciones de conservación declaradas, no certificadas" (ESC-DON-01):** lo compruebo en la aplicación. El texto es el que escribió el donante, la declaración la aceptó su usuario y ni el lote ni la respuesta tienen campos de certificación.
- **"Asignación con referencia estable" (ESC-DON-08):** lo compruebo buscando la asignación por reserva y clave, y verificando que sea la misma.

**Verificación**
- `ruff check` y `ruff format --check` pasan sin errores.
- `hexagonal_guard.py` da 0 violaciones y 4 avisos, ninguno en DON.
- `uv run pytest` sin `DATABASE_URL`: 386 pasan, 37 se omiten y 2 fallan.
- Con `DATABASE_URL`: 422 pasan y 3 fallan.
- Todas las fallas son las 3 conocidas de `tests/reservations_logistics/test_composicion.py` (T024). Sin base de datos solo aparecen 2 porque la de PostgreSQL se omite.

**Documentación**
- Research R6, la convención de pruebas de `tasks.md`, `plan.md` y `quickstart.md` explican ahora las dos formas de prueba: BDD para estos seis escenarios y docstrings para todo el alcance.
- T073 a T077 están marcadas en `tasks.md`.
- La entrada PL-DON-27 de la bitácora recoge lo que falló y cómo se corrigió:
  - **BH:** el script de las roturas se cayó por la codificación de la salida de pytest en Windows. Revirtió `src/` solo y lo volví a correr.
  - **BI:** un paso de ESC-DON-48 comprobaba algo que él mismo dejaba listo, así que no probaba nada. Quité esa comprobación.
  - **BJ:** dos líneas pasaban de 100 caracteres; las corregí con `ruff format`.

`test_trazabilidad.py` no revisa la carpeta `bdd/`, así que las pruebas con docstring y las BDD se mantienen por separado.

**Herramientas usadas:**

- `Skill`: speckit-implement
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Write`: tests\donations_inventory\bdd\__init__.py
- `Write`: tests\donations_inventory\bdd\conftest.py
- `Write`: tests\donations_inventory\bdd\test_don_bdd.py
- `Edit`: tests\donations_inventory\bdd\test_don_bdd.py
- `Bash`
- `Bash`
- `Write`: [REDACTADO]\AppData\Local\Temp\claude\[REDACTADO]-Documents-DIPLOMADO-MODULO-3-Proyecto-RescateAlimentosColombia\90ca467a-0b23-4f40-9ee6-eb3e3fb9968e\scratchpad\mutar_don.py
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
- `Bash`
