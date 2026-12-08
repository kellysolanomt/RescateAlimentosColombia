# Defectos sembrados

Fecha: 2026-12-07 · base `origin/develop` (`b9730b1`) · Claude Code (Claude Opus 5.5) generó los casos; David revisó lo esperado frente a lo observado.

```text
git worktree add --detach <tmp> origin/develop
python skills/ai-code-reviewer/evidence/sembrar.py --raiz <tmp>
python skills/ai-code-reviewer/scripts/revisar_cambios.py --raiz <tmp> --base origin/develop
git worktree remove --force <tmp>
```

`sembrar.py` escribe tres archivos sin confirmar: `application/sembrado.py` en CUM, `tests/compliance_traceability/test_sembrado.py` y `docs/specs/sembrado.md`. La marca de autoría de IA se arma por partes al ejecutarse, para que no quede escrita en el repositorio.

## Defectos

| Caso | Esperado | Observado |
|---|---|---|
| `except Exception: pass` | `ERROR-TRAGADO` | ✅ `sembrado.py:15` |
| `print` en `application/` | `PRINT` | ✅ `:17` |
| `float(datos["cantidad"])` | `FLOAT-CANTIDAD` | ✅ `:18` |
| `datetime.now()` | `FECHA-SIN-ZONA` | ✅ `:19` |
| `requests.get(url)` | `SIN-TIEMPO-LIMITE` | ✅ `:20` |
| `log.info(..., extra={"imagen": …})` | `AVISO-LOG-SENSIBLE` | ✅ `:21` |
| `except KeyError: pass` | `AVISO-EXCEPT-PASS` | ✅ `:24` |
| prueba sin `assert` ni llamadas | `PRUEBA-SIN-AFIRMACION` | ✅ `test_sembrado.py:7` |
| `test_esc_cum_99` sin `@RF-` | `AVISO-PRUEBA-SIN-RF` | ✅ `:11` |
| prueba que solo llama a `int("1")` | `AVISO-PRUEBA-SIN-AFIRMACION` | ✅ `:25` |
| ruta `src/…/no_existe.py` | `REF-INEXISTENTE` | ✅ `sembrado.md:3` |
| enlace a `ADR-999.md` | `ENLACE-ROTO` | ✅ `:5` |
| `` `test_esta_prueba_no_existe` `` | `AVISO-PRUEBA-INEXISTENTE` | ✅ `:7` |
| `gemini-2.0-flash` | `AVISO-MODELO-IA` | ✅ `:9` |
| marca de autoría de IA | `MARCA-IA` | ✅ `:10` |

Resultado: 9 hallazgos y 6 avisos, salida `1`. **15 de 15 detectados.**

## Controles de falso positivo

Ninguno debe aparecer en la salida, y ninguno apareció:

- `except Exception` que registra con `log.exception`;
- `except Exception as error` que usa el error;
- `except ValueError: raise`;
- `requests.get(..., timeout=5)`;
- `extra={"prevalidacionId": …}`;
- `Decimal(...)` y `datetime.now(UTC)`;
- `@RF-CUM-01 @ESC-CUM-98` en el docstring;
- el RF en el nombre (`test_rf_cum_01_esc_cum_97_…`);
- `with pytest.raises(...)`;
- un escenario de pytest-bdd con `pass`;
- una ruta y un enlace que existen, y nombres de prueba y de módulo que existen.

**11 de 11 sin falso positivo.**

## Límites que esta siembra no cubre

Ver "Límites conocidos" en `SKILL.md`. Por ejemplo, una ruta citada sin su carpeta raíz no se revisa, y un `except Exception` justificado sale igual como hallazgo.
