# Sesión de DON: Skill hexagonal-guard y revisión de la PR #14

## Usuario (2026-12-06 21:18 UTC)

> [Texto pegado]
>
> Soy Kelly (Grupo 2, RescateAlimentos Colombia). Estoy en la Entrega 2, en mi rama
> feature/donations-inventory-e2. Vamos a construir la Skill E2 `hexagonal-guard`
> (tarea K2-04 de docs/plan/plan-entrega-2.md).
>
> Lee primero:
> - docs/plan/plan-entrega-2.md (sección "Skills nuevas": qué hace la Skill y qué evidencia
>   lleva; cada Skill tiene SKILL.md, script si aplica y evidence/).
> - docs/architecture/adr/ADR-001.md (las 7 reglas de dependencia en Consecuencias) y
>   ADR-002.md (reglas de esquemas y migraciones).
> - skills/contract-checker/ en la rama origin/feature/reservations-logistics-e2 (la Skill
>   de Jose) y .opencode/skills/rtm-auditor/ como referencia de formato y de script
>   determinista.
> - skills/revision-humana.md (dónde van los errores reales de la IA, distinto de la
>   evidencia de defectos sembrados).
>
> Qué debe verificar la Skill:
> 1. Imports de Python por capa y por contexto según ADR-001, incluidos los transitivos
>    (p. ej. shared/contratos/inventario.py → shared/uow.py → SQLAlchemy).
> 2. Que los .sql de cada carpeta de migraciones solo usen su propio esquema (ADR-002).
>
> Condiciones:
> - Debe diferenciarse de la Skill `hexagonal-architecture` de la práctica guiada (Ruff
>   TID251 por capas): la nuestra agrega fronteras entre contextos, imports transitivos y
>   la revisión de SQL. Evalúa si conviene combinar Ruff banned-api con un script propio.
> - Evidencia: violaciones reales encontradas en el código del equipo (develop y las ramas
>   de cada contexto, sin modificarlas) más defectos sembrados en una copia aparte.
> - Muéstrame el prompt antes de ejecutar, genera en modo Plan, y registra en mi bitácora
>   (docs/specs/donations-inventory/prompt-logbook.md, sigue PL-DON-12).
>
> Empieza proponiéndome el diseño de la Skill (estructura de archivos, reglas y cómo se
> ejecuta), sin escribir archivos todavía.
>
> [Fin del texto pegado]

## Claude

Estoy leyendo el código real (develop y la rama de RES) para basar el diseño en violaciones concretas; sigo.

Ya leí el plan, las ADR, la Skill de Jose, rtm-auditor y el código de `develop` y de la rama de RES. Ahora escribo el diseño en el archivo del plan.

Escribo el script.

Funciona sobre el repo como se esperaba. Ahora las copias de cada rama y Ruff.

Detecté un falso positivo: `SQL-PY-AJENO` marca el SQL de RES sobre su propio esquema `res`. Lo depuro.

Ahora la copia sembrada en el scratchpad (aparte del repositorio).

Los 16 defectos sembrados se detectan y ningún control se marca. Las ramas reales quedan igual. Pruebo la salida 2 y genero el parche.

La primera `exit=0` viene del `sed` del pipe, no del script. Corrijo la codificación de stderr (`An�lisis`) y verifico de nuevo.

Compruebo que el parche se reproduce sobre una extracción nueva de `develop`.

Antes de escribir el fragmento de Ruff en `SKILL.md`, verifico cómo trata TID251 los submódulos y miembros para no documentar algo sin probar.

Agrego la entrada PL-DON-12 a la bitácora. Las letras de fallo siguen después de AH.

Terminé la Skill `hexagonal-guard`, pero no hice commit: falta que revises la evidencia, y PL-DON-12 lo deja como `[PENDIENTE]`.

**Lo que agregué**
- `skills/hexagonal-guard/SKILL.md`: cuándo usarla, cómo ejecutarla, la tabla de códigos, el orden para corregir, la revisión que el script no cubre, el formato del reporte y la comparación con Ruff TID251.
- `scripts/hexagonal_guard.py`: solo usa la biblioteca estándar y devuelve 0, 1 o 2. Pasa `ruff check` y `ruff format --check`.
- `evidence/`: `violaciones-reales.md`, `defectos-sembrados.md` y `defectos-sembrados.patch`.
- Entrada **PL-DON-12** en tu bitácora.

**Violaciones reales.** Revisé `develop` (`e86dd90`), RES (`28d96be`) y tu rama (`a45215b`) sobre copias extraídas, sin tocar las ramas. Las tres dan lo mismo: 2 violaciones y 1 aviso.
- La única violación real es la cadena `shared/contratos/inventario.py → shared/uow.py → sqlalchemy`, la de la regla 7 de ADR-001. El script la marca como "conocida" y la sigue contando hasta que se corrija.
- Ruff TID251 no la detecta. Lo comprobé con Ruff 0.17.6: sí marca submódulos y miembros, pero no los imports transitivos.
- RES no tiene violaciones propias. IAM y CUM todavía no tienen rama E2 en el remoto.

**Defectos sembrados.** El script detecta los 14 casos con su código y no marca ninguno de los 5 controles (comentarios, literales, alias `r.id`, docstring). El parche da la misma salida sobre una copia nueva de `develop`.

**Dos errores míos en el script, corregidos y anotados como AI y AJ en PL-DON-12:**
- **AI:** las rutas de las migraciones se armaban al revés, así que ningún `.sql` de contexto se revisaba. Lo descubrí por un falso positivo en RES.
- **AJ:** el script ignoraba las tablas seguidas de `(`, y por eso `CREATE TABLE t (…)` sin esquema no se marcaba. Lo atrapó el defecto sembrado S12.

**Cambios frente al diseño aprobado:**
- `SQL-SIN-ESQUEMA` ya no revisa `FROM` ni `JOIN`, porque daban falsos positivos. Una lectura de otro esquema se sigue detectando por el nombre calificado.
- `R7` solo sigue cadenas que empiezan en un import permitido; los prohibidos ya salen como R1 o R2.

**Te falta decidir:**
1. Si AI y AJ también van a `skills/revision-humana.md` como RH-DON-02 y RH-DON-03. Las detectó la propia evidencia, no una revisión del equipo, así que por ahora solo están en la bitácora.
2. Si le pasas a David esta propuesta RH-SHA-02 (no la escribí en su sección):
   > **RH-SHA-02 — El puerto `UnidadDeTrabajo` arrastra SQLAlchemy.** `shared/uow.py` importa `sqlalchemy` al cargarse, y `shared/contratos/inventario.py` lo importa. Así, cualquier `application/` que use el contrato de inventario carga el framework, contra ADR-001 reglas 2 y 7. Categoría `regla-rota`. Lo detectó `hexagonal-guard` (`R7-TRANSITIVO`). Ruff TID251 no lo detecta. Corrección propuesta: mover el `Protocol` a un módulo sin frameworks y no exponer `sqlalchemy.Connection` en el tipo de `conexion`.
3. El commit. Propongo `feat(skills): agrega la Skill hexagonal-guard con su evidencia`, sin la línea de coautoría por AGENTS.md §5.7. Lo hago cuando me digas.

**Herramientas usadas:**

- `Bash`: Read Skills section of E2 plan and list relevant dirs
- `Bash`: Read ADR-001, ADR-002 and human review log
- `Bash`: Fetch remotes and read Jose's contract-checker skill
- `Bash`: Read contract-checker evidence and rtm-auditor skill
- `Bash`: List source files per branch and pyproject on develop
- `Bash`: Inspect imports and SQL in RES branch and shared
- `Bash`: Check contexto imports, RES ports, migrator, and logbook PL-DON-12
- `Bash`: Look for practice skill references and tool versions
- `Bash`: Search guided-practice PDFs for the hexagonal-architecture skill
- `Bash`: Extract practice-PDF pages mentioning TID251 with temporary pypdf
- `Bash`: Print guided-practice pages about the hexagonal skill
- `Write`: [REDACTADO]\.claude\plans\pasted-content-id-9f99-soy-kelly-warm-balloon.md
- `ToolSearch`: select:ExitPlanMode
- `ExitPlanMode`
- `Bash`: Refetch remotes and read package init files
- `Write`: skills\hexagonal-guard\scripts\hexagonal_guard.py
- `Edit`: skills\hexagonal-guard\scripts\hexagonal_guard.py
- `Edit`: skills\hexagonal-guard\scripts\hexagonal_guard.py
- `Bash`: Run the guard on the current repo
- `Bash`: Extract branches to scratchpad, run guard, lint script
- `Bash`: Debug schema-to-context mapping
- `Bash`: Fix path ordering, format, lint and rerun on branches
- `Bash`: Show R7 loop and unused constant
- `Bash`: Refine R7 to follow only allowed first hops and rerun
- `Bash`: Build seeded copy of develop and run the guard
- `Bash`: Remove parenthesis exclusion and rerun seeded and real copies
- `Bash`: Test exit 2 and save seeded-defects patch
- `Bash`: Fix stderr encoding, retest exit 2, lint, show patch head
- `Bash`: Reapply patch on fresh develop copy and compare outputs
- `Bash`: Test Ruff TID251 behavior on modules and submodules
- `Write`: skills\hexagonal-guard\SKILL.md
- `Edit`: skills\hexagonal-guard\SKILL.md
- `Bash`: Capture final literal outputs for evidence
- `Write`: skills\hexagonal-guard\evidence\violaciones-reales.md
- `Write`: skills\hexagonal-guard\evidence\defectos-sembrados.md
- `Edit`: skills\hexagonal-guard\evidence\defectos-sembrados.md
- `Bash`: Read logbook header and tail
- `Bash`: Append PL-DON-12 to DON logbook and show status

## Usuario (2026-12-06 22:20 UTC)

> indicame cual es el problema de David que debe corregirse

## Claude

## El problema en `shared/` que tiene que corregir David

**En una frase:** el puerto `UnidadDeTrabajo`, que la capa de aplicación puede importar según ADR-001, está en el mismo archivo que su implementación con SQLAlchemy. Por eso, quien importe el puerto carga SQLAlchemy.

### Dónde está

`src/rescate/shared/uow.py` (en `develop`, commit `e86dd90`) tiene dos cosas en el mismo módulo:

```python
from sqlalchemy import Connection, Engine, text        # línea 22: se ejecuta al importar el módulo

class UnidadDeTrabajo(Protocol):                       # el PUERTO (interfaz)
    ...
    @property
    def conexion(self) -> Connection: ...              # la firma del puerto usa un tipo de SQLAlchemy

class UnidadDeTrabajoSql:                              # la IMPLEMENTACIÓN con PostgreSQL
    ...
```

Y `src/rescate/shared/contratos/inventario.py:18` lo importa:

```python
from rescate.shared.uow import UnidadDeTrabajo
```

### Por qué viola ADR-001

La cadena al importar es `contratos/inventario.py → shared/uow.py → sqlalchemy`.

- La regla 2 permite que `application/` importe `shared.contratos` y el puerto `UnidadDeTrabajo`, y le prohíbe importar frameworks. Hoy no se pueden cumplir las dos cosas: usar el contrato de inventario o la unidad de trabajo carga SQLAlchemy.
- Hay dos fallas:
  1. **Mezcla de puerto e implementación** en un solo módulo.
  2. **La firma del puerto usa `sqlalchemy.Connection`** en `conexion`, así que el contrato mismo depende del framework.

### A quién afecta

- **DON (tú):** tu capa de aplicación necesita `GestionInventario` para comprometer y liberar inventario. Cuando la implementes, `hexagonal-guard` va a marcar `R7-TRANSITIVO` en tu código aunque tú no hayas hecho nada mal.
- **RES:** hoy no le pasa, porque Jose declaró su propio `Protocol Transaccion` en lugar de importar el puerto común. Funciona, pero es una copia del contrato que puede desalinearse.
- **Ruff TID251 no lo ve**, porque revisa cada archivo por separado.

### Corrección propuesta (por PR a `shared/`, decide David)

1. Mover el `Protocol UnidadDeTrabajo` (y `FabricaUnidadDeTrabajo`) a un módulo sin frameworks, por ejemplo `shared/contratos/unidad_de_trabajo.py`, que solo use la biblioteca estándar.
2. Quitar `sqlalchemy.Connection` de la firma de `conexion`. Puede tiparse como `object` o con un `Protocol` mínimo propio; el adaptador de persistencia de cada contexto sí puede tratarla como `Connection`.
3. Dejar `UnidadDeTrabajoSql` en `shared/uow.py`, que importe el puerto desde el módulo nuevo y lo reexporte para no romper los imports actuales.
4. Cambiar `contratos/inventario.py` para que importe del módulo nuevo.
5. Al cerrar el PR: `hexagonal-guard` debe dar 0 violaciones en `develop`, y la regla 7 de ADR-001 deja de estar en `[PENDIENTE]`.

Ese es el texto de la propuesta RH-SHA-02. Puedo redactarle a David el mensaje para el PR o para el chat del equipo si quieres.

**Herramientas usadas:**

- `Bash`: Read uow.py and inventario usage of the port

## Usuario (2026-12-06 22:41 UTC)

> ya David va a corregirlo, por mientras esto fue lo que me dice: De acuerdo con la regla estricta, me parece mejor que bajarla. Hago el ajuste ahora en un PR pequeño hacia develop: muevo el protocolo UnidadDeTrabajo a un módulo sin frameworks, con Connection bajo TYPE_CHECKING, y shared/uow.py lo vuelve a exportar para no romper ninguna importación. Revisé las ramas y ningún domain/ ni application/ importa frameworks; era solo ese caso indirecto. Lo registro como RH-SHA-02. En ADR-001 sugiero dejar explícito que application/ puede usar shared/contratos, errores y eventos, y anotar como excepción aceptada el tipo Connection del protocolo.

## Claude

El plan de David está bien y coincide con lo que encontró la Skill: en las ramas revisadas solo estaba ese caso indirecto. Antes de que abra el PR conviene avisarle dos detalles, y después nos toca ajustar dos cosas de nuestro lado.

### Dos detalles para David

1. **`Connection` bajo `TYPE_CHECKING` falla al importar si no se difiere la anotación.** El proyecto usa Python 3.12, que evalúa la anotación `-> Connection` al definir la clase. Si `Connection` solo existe bajo `TYPE_CHECKING`, importar el módulo da `NameError`. Lo evita con `from __future__ import annotations` en el módulo nuevo, o escribiendo `-> "Connection"`.
2. **La reexportación en `shared/uow.py` puede fallar en Ruff.** Ruff marca el import con F401 (importado y no usado). Se evita con `__all__` o con el alias redundante `from … import UnidadDeTrabajo as UnidadDeTrabajo`.

Que me diga en qué módulo queda el protocolo. Si queda dentro de `shared/contratos/`, el script lo reconoce sin cambios.

### Lo que cambia de nuestro lado cuando se fusione su PR

**1. El script seguiría marcando `shared/uow.py`.** Hoy trata `rescate.shared.uow` como puerto permitido para `application/`. Después del PR, `uow.py` es la implementación SQL y va a seguir importando SQLAlchemy, así que el script daría `R7-TRANSITIVO shared/uow.py` aunque todo esté bien. Hay que:
- quitar `rescate.shared.uow` de los imports permitidos en `application/` y de los puertos. Así, si `application/` importa `uow` directamente, sale `R2-APLICACION` y la obliga a usar el módulo nuevo;
- actualizar la nota de "conocida" y el punto de `SKILL.md` sobre tipos bajo `TYPE_CHECKING`, para citar la excepción aceptada.

**2. Cambios en ADR-001** (es tuya, así que la editamos nosotras):
- **Regla 2:** "`rescate.<ctx>.application` importa su `domain`, `rescate.shared.contratos` (incluido el puerto `UnidadDeTrabajo`), `shared.errores` y `shared.eventos`; no importa frameworks ni `shared.uow`, que es la implementación SQL."
- **Regla 7:** cambiar el `[PENDIENTE]` por "Excepción aceptada: el protocolo `UnidadDeTrabajo` anota `conexion` con `sqlalchemy.Connection` solo bajo `TYPE_CHECKING`, para que los adaptadores de persistencia tengan el tipo. No se importa en tiempo de ejecución. Se acepta porque solo los adaptadores usan `conexion` (RH-SHA-02, PR #…)."

Después vuelvo a ejecutar la Skill sobre `develop`: debería dar 0 violaciones. Con eso actualizo `evidence/violaciones-reales.md` con el antes y el después, y agrego PL-DON-13 a tu bitácora. Ese antes y después es buena evidencia para el informe: la Skill detectó el problema, se corrigió y la verificación lo confirma.

### Qué recomiendo

Esperar a que se fusione su PR para hacer los dos cambios juntos. Si cambio la ADR o el script antes, describirían un módulo que todavía no existe en `develop`. Mientras tanto, puedo hacer el commit de la Skill tal como está, que sigue siendo correcto para el código actual. ¿Lo hago?

## Usuario (2026-12-06 22:43 UTC)

> si haz el commit, recuerda, no ponerte de coautor

## Claude

Hice el commit `d50a41f` en `feature/donations-inventory-e2`, a tu nombre y sin línea de coautor ni marcas de IA. No hice push.

Incluye:
- **La Skill:** `skills/hexagonal-guard/` con `SKILL.md`, el script y las tres piezas de evidencia.
- **La bitácora:** la entrada PL-DON-12. En "Revisión de Kelly" anoté que aprobaste el commit y que David está corrigiendo RH-SHA-02 por PR.

Cuando se fusione el PR de David:
1. Ajusto las reglas 2 y 7 de ADR-001.
2. Quito `shared.uow` de los módulos que el script acepta en `application/`.
3. Vuelvo a ejecutar la Skill sobre `develop`. Debería dar 0 violaciones; ese antes y después queda en la evidencia y en una entrada PL-DON-13.

Para publicar el commit: `git push`. La rama sigue a `origin/feature/donations-inventory-e2`, así que sube a tu propia rama y no a la de otro integrante.

**Herramientas usadas:**

- `Bash`: Update logbook review field and check branch state
- `Bash`: Commit the skill and logbook without co-author line

## Usuario (2026-12-06 22:44 UTC)

> Ya David subio un PR, revisalo para aprobarlo.

## Claude

Encontré la rama del PR: `feature/uow-sin-frameworks`. Reviso el diff contra `develop`.

El diff es pequeño y se lee bien. Ahora lo pruebo: Ruff, pytest, conflictos con el `develop` actual y `hexagonal-guard`. Uso un worktree en el scratchpad para no cambiar de rama.

47 pruebas pasan y 3 se saltan porque necesitan PostgreSQL. Verifico que la prueba nueva de verdad falla si vuelve el import anterior: debe fallar, no pasar siempre.

## Revisión del PR `feature/uow-sin-frameworks` (David, commit `b9f0178`)

**Puedes aprobarlo.** El código corrige el problema y lo verifiqué. Solo propongo corregir dos frases de su registro en `revision-humana.md`, sin bloquear la aprobación.

### Qué verifiqué

| Comprobación | Resultado |
|---|---|
| Conflictos con el `develop` actual (`d58441b`, ya incluye #10) | Ninguno |
| `ruff check` y `ruff format --check` | Sin errores |
| `pytest` | 47 pasan, 3 se saltan (requieren PostgreSQL) |
| ¿La prueba nueva falla de verdad? Volví a poner el import viejo en `inventario.py` | Falla con `Frameworks cargados por los contratos: sqlalchemy` |
| `hexagonal-guard` sobre el PR | Desaparece el hallazgo de `contratos/inventario.py` |

El código está bien hecho:
- El protocolo pasa a `shared/contratos/unidad_de_trabajo.py` sin frameworks.
- La anotación `-> "Connection"` va entre comillas, así que el import bajo `TYPE_CHECKING` no da `NameError`.
- `uow.py` reexporta el protocolo con `X as X`, que Ruff acepta.
- `fakes.py` importa el puerto desde el módulo nuevo.

`hexagonal-guard` todavía marca `shared/uow.py`. Eso es configuración de mi script, que trata `uow` como puerto; no es un problema del PR. Lo ajusto después de la fusión.

### Observaciones para David (no bloquean)

1. **"Cómo se detectó" en RH-SHA-02 no es exacto.** Dice "revisión humana de Kelly", pero la secuencia fue otra: la IA lo encontró al revisar los imports para ADR-001 (PL-DON-10), tú lo dejaste como `[PENDIENTE]` en la regla 7, y `hexagonal-guard` lo confirmó como `R7-TRANSITIVO` en develop, RES y DON (commit `d50a41f`). Importa para el informe, porque el registro es evidencia de control sobre la IA.
2. **La "Lección" se puede matizar.** Lo que falla es leer los imports archivo por archivo, como hace Ruff TID251. Un análisis estático transitivo sí lo detectó. La prueba de David (carga real del módulo) y la Skill (análisis estático, con la cadena y la línea exacta) se complementan.
3. **Sugerencia para después.** El docstring de la prueba habla de `domain/` y `application/`, pero solo importa módulos de `shared`. Si descubriera con `pkgutil` los módulos `rescate.*.domain` y `rescate.*.application`, cubriría automáticamente los contextos cuando lleguen.

### Comentario listo para pegar en el PR

> Aprobado. Verifiqué que no hay conflictos con develop, que ruff y pytest pasan (47 pasan y 3 se saltan sin PostgreSQL), y que la prueba nueva falla si se restaura el import anterior. `hexagonal-guard` ya no marca `contratos/inventario.py`; el hallazgo que queda en `uow.py` lo ajusto en la configuración de la Skill.
> Dos precisiones para RH-SHA-02 (no bloquean): (1) **Cómo se detectó:** la IA lo encontró al revisar los imports para ADR-001 (PL-DON-10), quedó como `[PENDIENTE]` en la regla 7 y `hexagonal-guard` lo confirmó como `R7-TRANSITIVO` en develop, RES y DON (`d50a41f`). (2) **Lección:** lo que no lo ve es la lectura de imports archivo por archivo (Ruff TID251); el análisis transitivo de la Skill sí lo detecta, y tu prueba con carga real lo complementa.
> Sugerencia a futuro: que la prueba descubra también los `domain/` y `application/` de cada contexto.

No tengo `gh` instalado, así que la aprobación la haces tú en GitHub. Cuando se fusione, ajusto el script y las reglas 2 y 7 de ADR-001, vuelvo a ejecutar la Skill sobre `develop` y registro el antes y el después en la evidencia y en PL-DON-13.

**Herramientas usadas:**

- `Bash`: List open pull requests
- `Bash`: Fetch and list recently updated remote branches
- `Bash`: Show PR commits and full diff against develop
- `Bash`: Create detached worktree, check merge conflicts, run guard on PR
- `Bash`: Run ruff and pytest on the PR worktree
- `Bash`: Inspect collection error cause
- `Bash`: Run PR tests with repo venv and PR source path
- `Bash`: Mutate import back and confirm new test fails, then restore
- `Bash`: Remove temporary worktree and confirm repo is clean

## Usuario (2026-12-06 22:47 UTC)

> ya active docker para que mires lo de a bd

## Claude

Docker ya está activo. Vuelvo a ejecutar las 3 pruebas de PostgreSQL que se habían saltado. Primero reviso cómo levanta la base el proyecto.

Las 3 de integración pasan. Corro la suite completa contra la base y reviso la advertencia.

Pasan las 50 pruebas. La advertencia es una deprecación de Starlette/httpx en las dependencias, ajena al PR. Borro la base temporal y el worktree.

Las pruebas con base de datos pasan: el PR de David (`b9f0178`) no rompe nada contra PostgreSQL. Puedes aprobarlo.

**Cómo lo probé:** levanté una base aparte (`pgvector/pgvector:pg16`) en el puerto 55432, sin tocar tu volumen `datos-bd` ni el puerto 5432. Al terminar borré el contenedor, el volumen y la red.

| Prueba | Resultado |
|---|---|
| Las 3 de integración (`-m integracion`) | Pasan: migraciones idempotentes, *outbox* confirmado o revertido con la transacción, publicador que reintenta conservando el id |
| Suite completa con `DATABASE_URL` | 50 pasan, ninguna se salta ni falla |
| Esquemas creados por las migraciones | `shared`, `iam`, `don`, `res` y `cum` |

Esto importaba porque la unidad de trabajo SQL (`UnidadDeTrabajoSql`) sigue en `shared/uow.py` y solo cambió de dónde viene el protocolo: la transacción compartida y el *outbox* funcionan igual. La única advertencia es una deprecación de Starlette sobre httpx en las dependencias; no tiene que ver con el PR.

Al comentario para el PR que te pasé antes puedes agregarle esta línea:

> Probado también con PostgreSQL (pgvector pg16): las 3 de integración y la suite completa pasan (50 de 50).

Las dos precisiones sobre RH-SHA-02 siguen en pie, sin bloquear la aprobación. Cuando se fusione, hago el ajuste de `hexagonal-guard` y de ADR-001.

**Herramientas usadas:**

- `Bash`: Read compose, env example, README test instructions, running containers
- `Bash`: Start isolated PostgreSQL container on port 55432
- `Bash`: Run PostgreSQL integration tests on the PR code
- `Bash`: Run full suite with DB, show warnings and created schemas
- `Bash`: Run full suite with DB and show warning summary
- `Bash`: Tear down temporary DB with volume and remove worktree

## Usuario (2026-12-06 22:55 UTC)

> ya se fusionó el PR, haz el ajuste de hexagonal-guard

## Claude

El PR #11 ya está en `develop`, y también se fusionó RES (#8), así que el `develop` actual trae código de un contexto. Leo las partes del script que cambian.

Se detectan los 14 defectos sembrados y ningún control se marca. S09 ahora da `R2-APLICACION` e indica dónde está el puerto. Actualizo `SKILL.md`, la evidencia, ADR-001 y la bitácora.

Ahora la evidencia: agrego el "después" sin borrar el "antes".

Por último, la entrada PL-DON-13. Antes reviso si la versión fusionada de RH-SHA-02 recogió las precisiones que sugerimos.

La versión fusionada no recogió las dos precisiones; las dejo anotadas como pendiente para David, porque es su sección. Escribo PL-DON-13.

Ya ajusté `hexagonal-guard` y ADR-001 al código fusionado. Sobre el `develop` actual (`0e5050e`, que trae el PR #11 y RES) da **0 violaciones y salida 0**. No hice commit.

**Script**
- `shared.uow` ya no cuenta como puerto para `application/`. Si se importa directamente, sale `R2-APLICACION` y el mensaje indica que el puerto está en `rescate.shared.contratos.unidad_de_trabajo`.
- El import de `Connection` bajo `TYPE_CHECKING` en el puerto sale como **aviso**: la excepción queda visible en cada ejecución, no oculta.
- Quité la nota "conocida", que ya no aplica.

**Resultados**

| Copia | Violaciones | Avisos | Salida |
|---|---|---|---|
| `develop` `0e5050e` | 0 | 2 (`main.py` y la excepción aceptada) | 0 |
| `develop` `e86dd90`, antes del PR #11 (control) | 1 (`R7` en `contratos/inventario.py`) | 1 | 1 |
| Copia con los defectos sembrados | 14, todas las esperadas | 3 | 1 |

El control con el `develop` anterior muestra que el script sigue detectando el problema si vuelve a aparecer. En la copia sembrada, ningún control de falso positivo se marca, y S09 ahora sale como `R2` en lugar de `R7`.

**ADR-001**
- **Regla 2:** nombra el módulo del puerto y excluye `shared.uow`.
- **Regla 7:** deja de ser `[PENDIENTE]` y registra la excepción aceptada: `Connection` solo bajo `TYPE_CHECKING` (RH-SHA-02, PR #11).

**Evidencia y bitácora:** agregué el "después" en `violaciones-reales.md` sin borrar el "antes", actualicé `defectos-sembrados.md` y añadí **PL-DON-13**, con la revisión de Kelly como pendiente.

Pendientes:
1. **En tu rama el script todavía da 1 violación.** Tu rama no tiene los cambios del PR #11 porque no incluye el `develop` nuevo. Desaparece cuando la actualices desde `develop`. No lo hice porque es una decisión de flujo de ramas.
2. **RH-SHA-02 se fusionó sin las dos precisiones que sugerimos** ("Cómo se detectó" y "Lección"). Es la sección de David; quedó anotado en PL-DON-13 para pedírselo.
3. **El commit**, cuando revises el diff. Propongo `feat(skills): ajusta hexagonal-guard y ADR-001 al puerto UnidadDeTrabajo sin frameworks`, sin coautor.

**Herramientas usadas:**

- `Bash`: Confirm merge in develop and locate script spots to change
- `Read`: skills\hexagonal-guard\scripts\hexagonal_guard.py
- `Read`: skills\hexagonal-guard\scripts\hexagonal_guard.py
- `Read`: skills\hexagonal-guard\scripts\hexagonal_guard.py
- `Bash`: Update script config, lint, run on new and old develop
- `Bash`: Apply seeded defects to new develop and run guard
- `Bash`: Locate lines to update in SKILL.md and ADR-001
- `Bash`: Update SKILL.md and ADR-001 rules 2 and 7
- `Bash`: Update real and seeded evidence with after-fix results
- `Bash`: Check merged RH-SHA-02 detection and lesson text
- `Bash`: Append PL-DON-13, lint, run guard on own branch, show status

## Usuario (2026-12-06 23:16 UTC)

> haz el commit, sin coautor

## Claude

Hice el commit `0c4597e` en `feature/donations-inventory-e2`, a tu nombre y sin línea de coautor. No hice push, y no queda nada pendiente de commit.

En "Revisión de Kelly" de PL-DON-13 anoté que aprobaste el commit y lo que queda para después.

Tu rama va **2 commits por delante** del remoto: este y `d50a41f`, la Skill inicial. Para publicarlos: `git push`. Sube a tu propia rama, `origin/feature/donations-inventory-e2`.

Siguen pendientes:
1. Actualizar tu rama desde `develop`. Hasta entonces, el script en tu rama da 1 violación, porque no tiene la corrección de David.
2. Pedirle a David las dos precisiones de RH-SHA-02 ("Cómo se detectó" y "Lección").

**Herramientas usadas:**

- `Bash`: Update review field and commit without co-author

## Usuario (2026-12-06 23:19 UTC)

> actualiza mi rama desde develop, o indicame como.

## Claude

Te propongo **merge** de `origin/develop` en tu rama, no rebase. Tus commits ya están publicados en `origin/feature/donations-inventory-e2`, y un rebase obligaría a hacer push forzado. Primero reviso si hay conflictos, sin tocar nada.

Hay un solo conflicto, en `skills/revision-humana.md`. Miro qué agregó cada lado.

Antes de cerrar el merge compruebo que el archivo resuelto es exactamente el de `develop` más tu entrada, y corro las verificaciones.

Todo pasa. Cierro el merge.

Tu rama ya está al día con `develop` (merge `410ec65`). No hice push.

**Por qué merge y no rebase:** tus commits ya estaban publicados en `origin/feature/donations-inventory-e2`. Un rebase los reescribe y obliga a un push forzado.

**Conflicto:** hubo uno, en `skills/revision-humana.md`. Tu rama agregó RH-DON-01 y `develop` agregó RH-RES-01 (Jose) y RH-SHA-02 (David). Quedaron las tres entradas, cada una igual a como la escribió su autor; tu RH-DON-01 va al final.

**Verificación después del merge:**
- `hexagonal-guard` sobre tu rama: **0 violaciones**, 2 avisos y salida 0. La violación que quedaba desapareció.
- `ruff check` y `ruff format --check` (src, tests y la Skill): sin errores.
- `pytest`: 64 pasan y 4 se saltan porque necesitan PostgreSQL.

Tu rama va 29 commits por delante del remoto: los 2 tuyos, los que vienen de `develop` y el merge. Para publicarla: `git push`. Sube a tu propia rama, sin forzar.

Si más adelante necesitas hacerlo tú:

```text
git fetch origin
git merge origin/develop
# si hay conflicto: editar el archivo, conservar lo de ambos lados, y luego
git add <archivo>
git commit
python skills/hexagonal-guard/scripts/hexagonal_guard.py
uv run ruff check src tests
uv run pytest
git push
```

Queda pendiente pedirle a David las dos precisiones de RH-SHA-02.

**Herramientas usadas:**

- `Bash`: Fetch and simulate merging develop into current branch
- `Bash`: Show each side's changes to the human-review log
- `Bash`: Start merge and resolve review log keeping all entries
- `Bash`: Verify resolution, stage, run guard, ruff and pytest
- `Bash`: Commit the merge and show resulting graph
