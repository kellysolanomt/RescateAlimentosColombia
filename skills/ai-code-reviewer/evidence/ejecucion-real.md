# ai-code-reviewer sobre cambios reales del equipo

Fecha: 2026-12-07. Herramienta: Claude Code (Claude Opus 5.5), que ejecutó el script y redactó este informe. David revisó cada hallazgo. Cada rama se extrajo a un worktree temporal, sin modificarla:

```text
git fetch origin pull/<N>/head:acr-<N>
git worktree add --detach <tmp> acr-<N>
python skills/ai-code-reviewer/scripts/revisar_cambios.py --raiz <tmp> --base <base>
```

## 1. Salida sobre cinco PR

| PR | Commit | Base | Archivos | Hallazgos | Avisos |
|---|---|---|---|---|---|
| #12 CUM (fusionado) | `b9730b1` | `ba424fc` | 36 | 0 | 16 |
| #13 ADR-004/007 | `488a347` | `origin/develop` | 9 | 0 | 2 |
| #15 cierre de analyze de CUM | `af8487c` | `origin/develop` | 11 | 0 | 0 |
| #16 IAM | `2e9ca8a` | `origin/develop` | 80 | 2 | 0 |
| #17 documentación de RES | `2623707` | `origin/develop` | 9 | 0 | 0 |

### Clasificación

| PR | Código | Dónde | Veredicto |
|---|---|---|---|
| #16 | `ENLACE-ROTO` | `docs/specs/identity-access/prompts/PL-IAM-16.md:13` | **Real.** El enlace `../../../skills/spec-to-tests/evidence/iam.md` resuelve a `docs/skills/…`. El archivo existe en `skills/spec-to-tests/evidence/iam.md`, cuatro niveles arriba. Corrección: `../../../../skills/…`. Se entrega a Yeiner, el dueño. |
| #16 | `ERROR-TRAGADO` | `src/rescate/identity_access/adapters/bootstrap.py:43` | **Para discutir con el autor.** Es un comando de consola. El `except Exception` devuelve el código 3 e imprime `inicializacion_no_disponible`; según su comentario, lo hace para no filtrar la URL ni las credenciales. La intención es válida, pero la causa se pierde. Se puede registrar `type(error).__name__` sin el mensaje, como hace CUM con `prevalidacion_degradada`. |
| #12 | `AVISO-PRUEBA-SIN-RF` (11) | `tests/compliance_traceability/*` | **Reales.** Las pruebas citaban `ESC-CUM-NN` sin `@RF-CUM-NN`. `/speckit-analyze` lo marcó por separado (F2) y se corrigió en #15, que ya sale sin avisos. |
| #12 | `AVISO-MODELO-IA` (5) | `config.py`, `.env.example`, `docker-compose.yml`, `revision-humana.md` | **Revisados.** `gemini-3.8-flash` está vigente según la documentación oficial (RH-SHA-04). `gemini-2.0-flash` aparece en el registro como el modelo retirado, que es justo lo que documenta. |
| #13 | `AVISO-MODELO-IA` (2) | `ADR-004.md:43, 79` | **Revisados.** El modelo vigente y la mención del retirado. |

La primera ejecución dio 11 hallazgos y 41 avisos en #16, y 19 avisos en #12. Al revisarlos, la mayoría resultaron falsos positivos del script, no del código:

- los escenarios de pytest-bdd se declaran con `pass` y afirman en sus pasos;
- IAM pone el RF en el nombre de la prueba (`test_rf_iam_01_esc_iam_…`);
- `print` es la salida correcta de un comando de consola;
- `gemini-prueba` es un nombre de prueba.

El script se ajustó para reconocer esos casos y se agregó un control por cada uno en `sembrar.py`. Los dos hallazgos de #16 y los avisos reales de #12 se mantuvieron.

## 2. Retrospectiva sobre errores ya detectados

Se corrió el script sobre el commit donde se introdujo cada error. Esto mide qué habría detectado la Skill si hubiera existido entonces.

| Error | Commit | ¿Lo marca el script? |
|---|---|---|
| RH-SHA-04, modelo retirado | `d58d746` (Fase 0) | **Sí, como aviso:** `AVISO-MODELO-IA src/rescate/shared/config.py:28 'gemini-2.0-flash'`. Verificarlo en la documentación lo habría atrapado en el mismo commit de la Fase 0 (5 de diciembre), un día antes de que Kelly lo marcara en el #13. |
| #13: ADR-004 citaba archivos y pruebas del PR #12 | `8e88760` | **En parte:** `AVISO-PRUEBA-INEXISTENTE` para `test_gemini_tiempo_limite_impuesto_por_el_adaptador`. No marca `adapters/ia/gemini.py`, porque está citada sin la carpeta raíz (límite conocido). |
| La misma ejecución sobre `d58d746` | `d58d746` | Marcó `test_evento_valido_cumple_el_catalogo` sin `assert`. La prueba es válida: comprueba que `validar` no lance. Por eso ese caso pasó a `AVISO-PRUEBA-SIN-AFIRMACION`. |

Errores registrados en `skills/revision-humana.md` y qué parte de la Skill los cubre. La categoría es la del registro:

| Entrada | Categoría | Script | Punto de la lista |
|---|---|---|---|
| RH-SHA-01 sonda sin tiempo límite | regla-rota | No (límite del lado del controlador de la base, no de HTTP) | 3, ejecutar el sistema |
| RH-RES-01 `ReservaCreada` sin vencimiento | contrato | No | 5 |
| RH-SHA-02 contrato que carga SQLAlchemy | regla-rota | No (lo cubre `hexagonal-guard`, `R7-TRANSITIVO`) | 5 |
| RH-CUM-01 prueba que miraba mensajes | prueba-enganosa | No (la prueba sí afirmaba) | 3 |
| RH-CUM-02 tabla distinta del plan | perdida-contexto | No | 6 |
| RH-SHA-04 modelo retirado | api-inventada | **Aviso** | 1 |
| RH-SHA-03 `requestId` perdido en consumidores | regla-rota | No | 6 |
| RH-CUM-03 renombre de puerto inventado | perdida-contexto | No | 1 |
| RH-CUM-04 NFR "por construcción" | otro (evidencia sobrestimada) | No | 2 |
| RH-CUM-05 ESC-CUM-17 "cubierto" | prueba-enganosa | No | 2 |
| RH-DON-01 rama con seguimiento ajeno | otro (ramas de Git) | No | 9 |
| RH-DON-02 `hexagonal-guard` sin `schema=` | prueba-enganosa | No | 3 |
| RH-IAM-01 evidencia propia aceptada | regla-rota | No | 4 |
| RH-IAM-02 fixture con el mismo error que el servicio | contrato / prueba-enganosa | No | 3 |
| RH-IAM-03 estado sintético que la base no admite | sin categoría en el registro | No | 3 |
| RH-IAM-04 firma inventada en una fixture | sin categoría en el registro | No (falló al ejecutar) | 1 |

**Conclusión.** El script detectó 1 de 16 errores reales, y como aviso. Los otros 15 se encontraron leyendo con una pregunta concreta (los puntos 1 a 6 cubren 14), ejecutando el sistema o con otra Skill. Por eso la Skill es sobre todo la lista. El script quita de la lectura lo mecánico (enlaces, rutas, errores tragados, marcas) y deja al revisor el juicio. Las afirmaciones sin medir (RH-CUM-04 y RH-CUM-05) fueron el error más repetido de la IA en este proyecto; ningún patrón sintáctico las distingue de una afirmación verdadera.
