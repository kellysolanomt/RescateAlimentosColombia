---
name: hexagonal-guard
description: Verifica que el código de RescateAlimentos respete las reglas de dependencia de ADR-001 (capas, fronteras entre contextos e imports transitivos) y las de esquemas de ADR-002 (cada migración y cada consulta solo usa su esquema). Úsala después de que la IA genere o cambie código en src/rescate, antes de cada PR a develop y antes de marcar la entrega.
---

# hexagonal-guard

Las fronteras del monolito modular no las impone la red ni la base de datos (ADR-001, ADR-002 regla 5): las impone esta Skill. Revisa lo que la IA genera, porque un agente con varias fuentes abiertas cruza capas y contextos sin avisar.

## Entradas

- `src/rescate/` del repositorio, o una copia extraída de otra rama (`--raiz`).
- `docs/architecture/adr/ADR-001.md` §4 (reglas 1–7) y `ADR-002.md` §4 (reglas 1–4).
- `src/rescate/shared/migraciones.py`: el script lee de `ESQUEMAS` qué carpeta de migraciones corresponde a cada esquema.

## Procedimiento

1. **Verificación determinista.** Desde la raíz del repositorio:

   ```text
   python skills/hexagonal-guard/scripts/hexagonal_guard.py [--raiz RUTA]
   ```

   Se ejecuta con `python` y no con `uv run`, porque solo usa la biblioteca estándar (Python ≥ 3.10). El script es la fuente de verdad para lo que se muestra en la tabla; no reproduzcas a mano esas comprobaciones. Si no corre, dilo y detente: no inventes un reporte. Para revisar otra rama sin cambiarse de rama ni modificarla:

   ```text
   git archive <rama> src | tar -x -C <carpeta-temporal>
   python skills/hexagonal-guard/scripts/hexagonal_guard.py --raiz <carpeta-temporal>
   ```

2. **Interpreta cada hallazgo** (una línea: `CODIGO  archivo:línea  mensaje`):

   | Código | Regla | Qué significa |
   |---|---|---|
   | `R1-DOMINIO` | ADR-001 r1 | `domain` importa algo que no es biblioteca estándar, su propio `domain`, `shared.errores` ni `shared.eventos` |
   | `R2-APLICACION` | r2 | `application` importa algo fuera de su contexto, `shared.contratos` (incluido el puerto `UnidadDeTrabajo`), `errores` y `eventos`. `shared.uow` es la implementación SQL y no se permite |
   | `R7-TRANSITIVO` | r1, r2, r7 | un import permitido llega, en tiempo de ejecución, a un paquete de terceros; se muestra la cadena. Incluye los puertos de `shared` (`contratos`, `errores`, `eventos`) |
   | `R4-CONTEXTO` | r4 | un contexto importa el interior de otro |
   | `R5-SHARED` | r5 | `shared` importa un contexto |
   | `R6-FAKES` | r6 | `shared.fakes` fuera de las pruebas y de `shared.dependencias` |
   | `SQL-ESQUEMA-AJENO` | ADR-002 r1, r3 | una migración nombra o crea otro esquema |
   | `SQL-FK-AJENA` | r2 | `REFERENCES` a la tabla de otro esquema |
   | `SQL-SIN-ESQUEMA` | r1 | tabla sin esquema en DDL o DML (`CREATE/ALTER/DROP TABLE`, `INSERT INTO`, `UPDATE`, `DELETE FROM`, `REFERENCES`, `INDEX … ON`) |
   | `SQL-SEARCH-PATH` | r1 | la migración depende de `search_path` |
   | `SQL-PY-AJENO` | r1, r3 | SQL dentro de un `.py` de un contexto que usa el esquema de otro contexto o `shared` (el *outbox* se escribe solo con `uow.registrar_evento`), o un `schema="<esquema ajeno>"` literal en una llamada (p. ej. `Table(..., schema="res")` de SQLAlchemy) |
   | `AVISO-TYPE-CHECKING` | — | import de terceros solo para tipos, en `domain`, `application` o un puerto de `shared`. No cambia la salida. En un puerto, la única excepción aceptada es `sqlalchemy.Connection` en `UnidadDeTrabajo.conexion` (ADR-001 r7); cualquier otro se corrige |
   | `AVISO-IMPORT-DINAMICO` | — | `importlib` con un nombre calculado (`main.py`); se revisa a mano |
   | `AVISO-SQL-DINAMICO` | — | en un contexto, `schema=` con un valor calculado o un f-string con SQL que interpola algo (`text(f"SELECT … FROM {e}.lote")`). Las partes literales se siguen revisando; lo interpolado se revisa a mano |

   Salida: `0` sin violaciones, `1` con violaciones, `2` si el análisis no pudo completarse (archivo con error de sintaxis, ruta inexistente).

3. **Corrige por la causa, no por el síntoma.** Corrige primero `R7`, porque un puerto de `shared` que arrastra un framework se lo pasa a todas las capas de aplicación que lo usan. Después corrige `R4`, `R5` y `R6`, luego `R1`, `R2` y por último SQL. La corrección la genera la IA con un prompt nuevo que cite la regla. No se silencia un hallazgo con una lista de excepciones: si el equipo acepta una excepción, se escribe en la ADR y el script la muestra como aviso, no la oculta. Vuelve a ejecutar el script después de cada corrección.

4. **Revisión semántica** (lo que el script no ve):
   - un puerto que expone en su firma un tipo de framework bajo `TYPE_CHECKING` distinto de la excepción aceptada en ADR-001 r7;
   - un contexto que declara su propio `Protocol` para no importar el puerto común (RES `Transaccion`): está permitido, pero el contrato puede desalinearse;
   - reglas de negocio en `adapters/` o en `composicion.py` en lugar de `domain/`;
   - datos de otro contexto obtenidos por un camino distinto de su puerto (por ejemplo, leyendo un evento como si fuera estado actual);
   - los `AVISO-SQL-DINAMICO`: qué valor toma en ejecución lo interpolado o el `schema=` calculado;
   - SQL armado por concatenación con `+` o con `.format()`, que el script solo ve en sus partes literales y sin aviso.

5. **Dónde se corrige.** En tu contexto, se corrige directamente. En otro contexto o en `shared/`, **no se edita**: se entrega el hallazgo a su dueño, con la salida del script (AGENTS.md §2), y un cambio en `shared/` va por PR.

6. **Reporte**:

   ```markdown
   ## hexagonal-guard — <fecha> — <rama y commit>
   - Script: N violaciones, M avisos (antes) → N' violaciones, M' avisos (después)
   - Corregido: <código> <archivo:línea>: <qué y con qué prompt>
   - Entregado a otros dueños: <contexto/dueño>: <código> <archivo:línea>
   - Avisos revisados: <código> <archivo>: <excepción aceptada o corrección>
   - Revisión semántica: <hallazgos o "sin hallazgos">
   ```

## Relación con Ruff TID251 (práctica guiada)

La Skill `hexagonal-architecture` de la práctica prohíbe imports por capa con Ruff (`TID251 banned-api`) y archivos `ruff.toml` jerárquicos. Se comprobó con Ruff 0.17.6 que TID251 prohíbe un módulo, sus submódulos y sus miembros (`from sqlalchemy.orm import Session` queda marcado). Sin embargo, revisa cada archivo por separado: `from rescate.shared.contratos.inventario import GestionInventario` no se marca, aunque antes de RH-SHA-02 cargaba SQLAlchemy por medio de `shared/uow.py`. Esta Skill agrega lo que Ruff no cubre: imports transitivos, fronteras entre los cuatro contextos con una sola regla, las reglas 5 y 6, y el SQL de ADR-002.

Ruff sí sirve para avisar mientras la IA escribe, dentro del `ruff check` que AGENTS.md §8 exige antes de cada PR. Este fragmento **no está aplicado**. Es una propuesta para que el equipo decida, por PR, porque requiere un `ruff.toml` en `domain/` y en `application/` de cada contexto (carpetas de sus dueños) y además el archivo anidado reemplaza la configuración de `pyproject.toml` si no lleva `extend`:

```toml
# src/rescate/<contexto>/domain/ruff.toml  (en application/ va el mismo contenido)
extend = "../../../../pyproject.toml"

[lint]
extend-select = ["TID251", "TID252"]

[lint.flake8-tidy-imports]
ban-relative-imports = "parents"

[lint.flake8-tidy-imports.banned-api]
"fastapi".msg = "ADR-001 r1: el dominio no importa frameworks"
"starlette".msg = "ADR-001 r1: el dominio no importa frameworks"
"pydantic".msg = "ADR-001 r1: el dominio no importa frameworks"
"sqlalchemy".msg = "ADR-001 r1: el dominio no importa persistencia"
"psycopg".msg = "ADR-001 r1: el dominio no importa persistencia"
"rescate.shared.fakes".msg = "ADR-001 r6: los fakes son para pruebas"
# Por contexto, los otros tres; por ejemplo, en donations_inventory:
"rescate.identity_access".msg = "ADR-001 r4: usa rescate.shared.contratos"
"rescate.reservations_logistics".msg = "ADR-001 r4: usa rescate.shared.contratos"
"rescate.compliance_traceability".msg = "ADR-001 r4: usa rescate.shared.contratos"
```

## Restricciones

- No modifiques las ramas que revisas: extráelas con `git archive` a una carpeta temporal.
- Un defecto sembrado a propósito va a `evidence/`. Un error real que cometió la IA y detectó el equipo va a `skills/revision-humana.md` (`RH-<CTX>-NN`) en la sección de su dueño.
- Si cambias el script, vuelve a aplicar `evidence/defectos-sembrados.patch` y confirma que todos los casos y controles siguen dando lo esperado.

## Validación de la Skill

- `evidence/violaciones-reales.md`: salida sobre `develop` y las ramas de contexto.
- `evidence/defectos-sembrados.md` y `defectos-sembrados.patch`: un defecto por regla y controles de falso positivo, con lo esperado frente a lo observado.

`[PENDIENTE: confirmar si OpenCode lee las Skills desde /skills o si se enlazan en .opencode/skills]` (plan-entrega-2).
