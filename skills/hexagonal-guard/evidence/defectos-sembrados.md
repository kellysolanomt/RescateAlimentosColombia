# Defectos sembrados (control de la Skill)

Los defectos se introdujeron **a propósito** en una copia de `origin/develop` fuera del repositorio (primero `e86dd90`; tras RH-SHA-02, `0e5050e`), para comprobar que el script los detecta. No son errores reales de la IA ni código del proyecto.

```text
git archive origin/develop src | tar -x -C <copia>
cd <copia> && git apply <repo>/skills/hexagonal-guard/evidence/defectos-sembrados.patch
python <repo>/skills/hexagonal-guard/scripts/hexagonal_guard.py --raiz <copia>
```

El parche crea seis archivos en DON y `shared`: `domain/lote.py`, `domain/validacion.py`, `application/publicar.py`, `adapters/persistence/lotes.py`, `adapters/persistence/migraciones/001_lotes.sql` y `shared/acoplado.py`. Cada línea sembrada lleva su identificador (`S..` para defectos, `C..` para controles).

## Resultado

| Caso | Qué se sembró | Esperado | Observado |
|---|---|---|---|
| S01 | `domain/lote.py`: `from fastapi import HTTPException` | `R1-DOMINIO` | `R1-DOMINIO lote.py:5` |
| S02 | `domain/lote.py`: `import sqlalchemy` dentro de una función | `R1-DOMINIO` | `R1-DOMINIO lote.py:14` |
| S03 | `application/publicar.py` → `domain/validacion.py` → `pydantic` | `R7-TRANSITIVO` en publicar (cadena de 3) y `R1-DOMINIO` en validacion | `R7-TRANSITIVO publicar.py:3` con `publicar -> domain.validacion -> pydantic`; `R1-DOMINIO validacion.py:3` |
| S04 | `application/publicar.py`: `from ...shared import bd` (relativo) | `R2-APLICACION` sobre `rescate.shared.bd` | `R2-APLICACION publicar.py:7 … rescate.shared.bd` |
| S05 | `domain/lote.py`: `from rescate.reservations_logistics.domain import reserva` | `R4-CONTEXTO` | `R4-CONTEXTO lote.py:7` |
| S06 | `shared/acoplado.py` importa `rescate.donations_inventory.domain` | `R5-SHARED` | `R5-SHARED acoplado.py:3` |
| S07 | `application/publicar.py`: `from rescate.shared.fakes import …` | `R6-FAKES` | `R6-FAKES publicar.py:5` |
| S08 | `domain/lote.py`: `from sqlalchemy import Connection` bajo `TYPE_CHECKING` | `AVISO-TYPE-CHECKING`, sin `R1` | `AVISO-TYPE-CHECKING lote.py:10` |
| S09 | `application/publicar.py`: `from rescate.shared import uow` (módulo importado como atributo) | `R2-APLICACION` sobre `rescate.shared.uow`, con la pista del puerto (antes de RH-SHA-02: `R7-TRANSITIVO`) | `R2-APLICACION publicar.py:4 … (el puerto está en rescate.shared.contratos.unidad_de_trabajo)` |
| S10 | `001_lotes.sql`: `REFERENCES res.reserva (id)` | `SQL-FK-AJENA` | `SQL-FK-AJENA 001_lotes.sql:4` |
| S11 | `001_lotes.sql`: `CREATE TABLE … res.espejo` | `SQL-ESQUEMA-AJENO` | `SQL-ESQUEMA-AJENO 001_lotes.sql:8` |
| S12 | `001_lotes.sql`: `CREATE TABLE lote_sin_esquema (…)` | `SQL-SIN-ESQUEMA` | `SQL-SIN-ESQUEMA 001_lotes.sql:9` (después de la corrección; ver abajo) |
| S13 | `001_lotes.sql`: `SET search_path TO don` | `SQL-SEARCH-PATH` | `SQL-SEARCH-PATH 001_lotes.sql:10` |
| S14 | `adapters/persistence/lotes.py`: `text("SELECT … FROM res.reserva …")` | `SQL-PY-AJENO` | `SQL-PY-AJENO lotes.py:6` |
| C01 | comentario `--` que menciona `res.reserva` | nada | nada |
| C02 | comentario `/* */` que menciona `iam.usuario` | nada | nada |
| C03 | literal `DEFAULT 'copiado de res.reserva'`; `INDEX … ON don.lote`; `DO UPDATE SET` | nada | nada |
| C04 | `SELECT r.id FROM don.lote AS r WHERE r.nota = 'res.reserva'` (alias y literal) | nada | nada |
| C05 | docstring con «SELECT sobre res.reserva» | nada | nada |
| E01 | archivo con error de sintaxis en otra copia | salida 2 | `Análisis incompleto: … invalid syntax`, salida 2 |
| E02 | `--raiz` inexistente | salida 2 | `Análisis incompleto: no existe …`, salida 2 |

Total sobre `0e5050e`: `Violaciones: 14 · Avisos: 3`, salida 1. Las 14 violaciones vienen de los 13 defectos que son violaciones (S08 es un aviso y S03 da dos hallazgos). Los avisos son S08, `main.py:48` y la excepción aceptada de `contratos/unidad_de_trabajo.py:19`. Sobre `e86dd90`, antes de RH-SHA-02, el total era `16 · 2`: se sumaban las dos `R7-TRANSITIVO` reales de `shared`. Al aplicar el parche sobre una extracción nueva de `develop` se obtuvo una salida idéntica (`diff` vacío).

## Un defecto que no se detectó al principio

En la primera ejecución sobre la copia sembrada, **S12 no se detectó**. El script ignoraba un nombre de tabla seguido de `(`, una exclusión pensada para funciones después de `FROM`. Pero `CREATE TABLE t (`, `INSERT INTO t (` y `REFERENCES t (` también llevan paréntesis, así que la regla `SQL-SIN-ESQUEMA` casi nunca se habría disparado en migraciones reales. Se quitó la exclusión (el script ya no revisa `FROM` ni `JOIN` en migraciones, que era donde tenía sentido) y se repitieron todos los casos: S12 se detecta y ningún control se marca. Registro en PL-DON-12.

## Ronda 2: `schema=` y f-strings (revisión de la PR #14)

La revisión humana de la PR #14 encontró dos casos que el script no veía: `Table("lote", MetaData(), schema="res")` (un esquema ajeno sin ninguna palabra SQL alrededor) y el SQL armado con f-string, que solo se revisaba en sus partes literales y sin avisar (RH-DON-02). Se agregó `revisar_sql_dinamico` y se sembró una ronda nueva sobre `origin/develop` (`0e5050e`), en una copia aparte:

```text
git archive origin/develop src | tar -x -C <copia>
cd <copia> && git apply <repo>/skills/hexagonal-guard/evidence/defectos-sembrados-ronda2.patch
python <repo>/skills/hexagonal-guard/scripts/hexagonal_guard.py --raiz <copia>
```

El parche crea `donations_inventory/adapters/persistence/esquemas.py`.

| Caso | Qué se sembró | Esperado | Observado |
|---|---|---|---|
| S15 | `Table("espejo", MetaData(), schema="res")` | `SQL-PY-AJENO` | `SQL-PY-AJENO esquemas.py:10 … schema='res'` |
| S16 | `Table("lote", metadata, schema=esquema)` (variable) | `AVISO-SQL-DINAMICO` | `AVISO-SQL-DINAMICO esquemas.py:12 esquema calculado en schema=` |
| S17 | `text(f"SELECT * FROM {esquema}.lote")` | `AVISO-SQL-DINAMICO` | `AVISO-SQL-DINAMICO esquemas.py:14` |
| S18 | `text(f"SELECT * FROM res.reserva WHERE lote_id = '{lote_id}'")` | `SQL-PY-AJENO` por la parte literal y `AVISO-SQL-DINAMICO` | los dos, en `esquemas.py:16` |
| C06 | `Table("lote", MetaData(), schema="don")` (esquema propio) | nada | nada |
| C07 | `f"Lote {lote_id} no encontrado"` (sin SQL) | nada | nada |
| C08 | `Table("auxiliar", MetaData(), schema=None)` | nada | nada |

Total: `Violaciones: 2 · Avisos: 5`, salida 1 (S15, S18; S16, S17, S18 más los dos avisos de siempre). **Regresión:** la ronda 1 sobre `0e5050e` da una salida idéntica con el script anterior y con el nuevo (`diff` vacío; `14 · 3`).

**Código real:** sobre `origin/develop` no aparece ningún aviso nuevo (`0 · 2`). Sobre la rama de CUM (`origin/feature/compliance-traceability-e2`) aparecen dos `AVISO-SQL-DINAMICO` en `compliance_traceability/adapters/persistence/auditoria.py:67` y `:76`: interpolan la lista de columnas (`{_COLUMNAS}`) y el esquema `cum` está escrito de forma literal. Revisados a mano: correctos, sin violación.

## Límites conocidos

- El SQL armado por concatenación (`+`) o con `.format()` solo se revisa en sus partes literales y no genera aviso. El f-string sí genera `AVISO-SQL-DINAMICO` desde la ronda 2.
- Un alias de tabla que se llame como un esquema (`res`, `don`, `iam`, `cum`, `shared`) daría un falso `SQL-ESQUEMA-AJENO` o `SQL-PY-AJENO`. Se evita no usando esos nombres como alias.
- `SQL-SIN-ESQUEMA` no revisa `FROM` ni `JOIN` (CTE, `EXTRACT(… FROM …)` y `IS DISTINCT FROM` darían falsos positivos). Una lectura de otro esquema sí se detecta por el nombre calificado.
