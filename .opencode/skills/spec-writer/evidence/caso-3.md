# Caso 3 — «Lote elegible» y «lote vigente», más las respuestas de Jose a P-DON-05

Fecha: 30-nov-2026 · Contexto: DON · Ejecutado por: Kelly con Claude Code (Claude Opus 5.5) · Skill: `spec-writer` v2 · Bitácora: PL-DON-08

## Entrada

- **Tipo:** cambio en `domain.md` hecho por su dueña (Kelly), en el papel de `domain-modeler`.
- **Cambios, ya decididos con Jose el 30-nov:**
  1. **Lenguaje ubicuo.** «Lote elegible» (`Publicado` con plazo y fecha vigentes) se exige para **comprometer**. «Lote vigente» (`Publicado` o `Agotado` con plazo y fecha vigentes) se exige para **consumir** y para que una liberación devuelva unidades. Origen: Jose preguntó si `Publicado` se exige solo para reservas nuevas, porque una reserva que agota el lote debe poder recogerse.
  2. **Atomicidad.** La recogida en RES y el cierre de la asignación en DON van en la misma transacción; si uno falla, se revierte todo.
  3. **Retiro.** DON rechaza el retiro voluntario con asignaciones `Comprometida` y lo permite cuando no queda ninguna.
  4. **Carga.** Se mantienen 20 RPS como meta de la prueba de carga del compromiso, el mismo valor que en RES.
- **Particularidad del caso:** es un cambio de **término**, no de comportamiento, y afecta varios requisitos a la vez. Prueba que la Skill conserva los IDs y no cambia más de lo que el término exige.

## Salida esperada (escrita antes de editar)

| Qué | Esperado |
|---|---|
| RF-DON-02 (comprometer) | **Sin cambios.** Ya exige «elegible», que es el término correcto para comprometer. *El prompt lo listaba entre los afectados; al revisarlo, no aplica* |
| RF-DON-03 (liberar) | «elegible» → «vigente» en la rama que devuelve unidades |
| RF-DON-04 (consumir) | Exige un lote vigente; agrega la atomicidad con RES y la reversión |
| RF-DON-05 (catálogo) | Sin cambios: «lotes elegibles» es correcto, porque el catálogo ofrece lo que se puede reservar |
| RF-DON-08 (retiro) | Agrega el escenario del retiro rechazado; se quita la fila de la tabla de pendientes |
| NFR-DON-01 | Se quita el `[PENDIENTE]` de la carga y queda 20 RPS acordado con Jose |
| ESC-DON-14 | Cambia el texto «Agotado y elegible» por «Agotado y vigente»; conserva el ID |
| Escenarios nuevos | **ESC-DON-42** (reversión si falla la recogida en RES) y **ESC-DON-43** (retiro rechazado con reservas activas). Son los siguientes números libres de la especificación vigente; los 42 y 43 del caso 1 nunca se publicaron (C-5) |
| Reglas | Sin cambios en ninguna tabla. ESC-DON-42 lleva `@RN-07`. ESC-DON-43 no lleva regla, porque un rechazo no modifica nada que auditar |
| `traceability.csv` | Solo cambian las filas de RF-DON-04 y RF-DON-08 |
| Alcanzabilidad | Los dos escenarios nuevos son alcanzables: una falla en RES dentro de la transacción, y un retiro que pide el donante (`Posterior`) |
| `audit_rtm.py` | 0 errores, 17 avisos, 43 escenarios |
| Fuera de alcance | Jose (RES): su especificación debe decir que la recogida y el cierre de la asignación son atómicos, y que el retiro se rechaza con reservas activas |

## Salida observada

| Qué | Observado | ¿Igual a lo esperado? |
|---|---|---|
| RF-DON-02 y RF-DON-05 | Sin cambios | Sí. El prompt listaba RF-DON-02 entre los afectados, pero la Skill comprobó que «elegible» es correcto para comprometer y no lo tocó |
| RF-DON-03 | Rama «vigente» y una frase en la justificación sobre cómo un lote `Agotado` recupera la elegibilidad | Sí (la frase extra explica el término) |
| RF-DON-04 | Exige un lote vigente (`Publicado` o `Agotado`), con la aclaración de Jose sobre las reservas que agotan el lote, más la atomicidad y la reversión | Sí |
| RF-DON-08 | Regla del retiro con reservas activas y ESC-DON-43; se quitó la fila de la tabla de pendientes | Sí |
| NFR-DON-01 | 20 RPS acordados con Jose; se quitó el `[PENDIENTE]` | Sí |
| ESC-DON-14 | Título y `Dado`: «agotado que sigue vigente»; mismo ID | Sí |
| Escenarios nuevos | ESC-DON-42 (`@RF-DON-04 @RN-07`, reversión) y ESC-DON-43 (`@RF-DON-08`, sin regla) | Sí |
| Reglas | Sin cambios en ninguna tabla | Sí |
| `traceability.csv` | Solo cambiaron las filas de RF-DON-04 y RF-DON-08 | Sí |
| Alcanzabilidad | Ambos escenarios son alcanzables; no hay casos inalcanzables que reportar | Sí |
| `audit_rtm.py` | **0 errores**, 17 avisos, 43 escenarios | Sí |
| `git diff --stat` | `domain.md` (+12/−10), `requirements.md` (+9/−10), `scenarios.feature` (+18/−2), `traceability.csv` (+2/−2) | Sí |

**Diferencias esperado vs. observado:** ninguna en la edición. La diferencia útil está **en la entrada**: el prompt pedía actualizar RF-DON-02, y la Skill no lo hizo porque al comprobarlo ese requisito ya usaba el término correcto. Es la restricción «lo que no cambia no se toca».

**Origen del defecto que corrige este caso.** La confusión entre «elegible» y «vigente» la introdujo el modelo en PL-DON-06. Escribió «al consumir, el lote siempre está elegible» sin notar que, por definición, un lote `Agotado` no es elegible. La detectó Jose al revisar el PR, no la Skill ni el auditor. Como la v2 ya comprueba la alcanzabilidad pero no la **coherencia de términos con el lenguaje ubicuo**, se agrega esa comprobación (corrección C-6).

## Reporte de la Skill

```markdown
## spec-writer — 30-nov-2026 — lote elegible vs. vigente + respuestas de Jose (P-DON-05)
- Entrada: cambio en domain.md por su dueña (no hay domain-modeler)
- Esperado: modificar RF-DON-03, 04, 08, NFR-DON-01 y ESC-DON-14; nuevos ESC-DON-42 y 43; RF-DON-02 y 05 intactos
- Observado: lo mismo
- Diferencias esperado vs. observado: ninguna; el prompt sobreestimaba el alcance (RF-DON-02) y la Skill lo corrigió
- Casos inalcanzables (sin escenario): ninguno
- Fuera de alcance: Jose (RES): reflejar en su especificación la atomicidad de la recogida y el rechazo del retiro con reservas activas
- audit_rtm.py: 0 errores, 17 avisos
```
