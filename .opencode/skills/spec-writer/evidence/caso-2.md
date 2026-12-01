# Caso 2 — Faltante en una recogida parcial (P-DON-05, opción B decidida)

Fecha: 30-nov-2026 · Contexto: DON · Ejecutado por: Kelly con Claude Code (Claude Opus 5.5) · Skill: `spec-writer` v2 · Bitácora: PL-DON-07

## Entrada

- **Tipo:** cambio en `domain.md` hecho por su dueña (Kelly), en el papel de `domain-modeler`, que todavía no existe. Cambió lo siguiente:
  - atributo nuevo `cantidadFaltante` y el término «Cantidad faltante» en el lenguaje ubicuo;
  - I-LOT-5, con `− faltante` en la fórmula;
  - I-LOT-9, que define el destino de la diferencia;
  - la carga de `InventarioConsumido`;
  - P-DON-05, punto 1, marcado como resuelto.
- **Cambio:** «En una recogida parcial, la asignación se cierra por la cantidad comprometida completa. Se registran la cantidad entregada y la diferencia como faltante, en `cantidadFaltante`, separado de `cantidadNoAprovechada`. Las unidades faltantes no vuelven al catálogo».
- **Decisión:** **tomada** por Kelly y Jose el 30-nov. Se editan los archivos **reales** de `docs/specs/donations-inventory/`.
- **Diferencia con el caso 1:** el caso 1 probó la opción A sobre una copia y quedó como alternativa descartada. Su ESC-DON-41 nunca se publicó en la especificación vigente, así que el número 41 está libre (`SKILL.md`, paso 5, corrección C-5).

## Salida esperada (escrita antes de editar)

| Qué | Esperado |
|---|---|
| Requisito modificado | Solo **RF-DON-04**: el enunciado define el faltante y se elimina la nota de pendiente. Conserva el ID |
| Reglas de RF-DON-04 | Sin cambios: RN-07 y RN-08. El comportamiento nuevo no depende de la elegibilidad por plazo, así que no aplica RN-05, y no se agregan reglas por analogía (C-3) |
| Escenarios nuevos | **ESC-DON-41**: recogida parcial en un lote `Agotado`. Quedan 20 faltantes, el disponible sigue en 0, el lote sigue `Agotado` y el evento lleva entregadas y faltantes |
| Escenarios existentes | ESC-DON-01 a 40 intactos. ESC-DON-18 (entrega completa, sin faltante) y ESC-DON-20 siguen siendo ciertos |
| Alcanzabilidad (paso 4) | El escenario nuevo es alcanzable: el lote está elegible al consumir (§3.4) |
| Otros requisitos | Intactos, incluido RF-DON-03 (liberar) |
| Tabla de pendientes de `requirements.md` | Se quita la fila de la recogida parcial |
| `traceability.csv` | Solo cambia la fila de RF-DON-04 |
| `audit_rtm.py` | 0 errores; los mismos 17 avisos esperados |
| Fuera de alcance | David (CUM): los indicadores deben distinguir faltante de no aprovechado, y `InventarioConsumido` lleva el faltante (P-DON-04). Jose (RES): sin cambios en RES, porque RF-RES-04 ya registra el faltante |

## Ejecución (paso a paso según `SKILL.md` v2)

1. **Delimitación.** Cambia el destino de `cantidad − cantidadConsumida` al consumir en una recogida parcial. Contexto: DON. Sin ambigüedad: la decisión y el campo están definidos en `domain.md` (I-LOT-9).
2. **Salida esperada:** la tabla anterior, escrita antes de editar.
3. **Afectados:**
   - **RF-DON-04:** enunciado, justificación y criterios, y se quita la nota de pendiente.
   - **Sin cambios:** RF-DON-03, porque liberar no consume; RF-DON-02 y 05 a 09; y los NFR.
   - **ESC-DON-18:** sigue siendo cierto, porque una entrega completa deja 0 faltantes.
4. **Alcanzabilidad.** Al consumir, el lote está elegible (`Publicado` o `Agotado`), así que el escenario se plantea sobre un lote `Agotado`. No hay casos inalcanzables que reportar. El cambio tampoco choca con ninguna invariante: I-LOT-5 ya incluye `− faltante`.
5. **Edición mínima:** las cinco ediciones de RF-DON-04 y su fila de la RTM, más el escenario nuevo **ESC-DON-41**, el primer número libre de la especificación vigente.
6. **Verificación:**
   - `audit_rtm.py`: 0 errores.
   - Relectura de ESC-DON-41 contra el paso 4: es alcanzable y su `Entonces` verifica las cuatro partes del enunciado (asignación cerrada por 30, 20 faltantes, disponible sin cambio y evento con entregadas y faltantes).

## Salida observada

| Qué | Observado | ¿Igual a lo esperado? |
|---|---|---|
| Requisito modificado | Solo RF-DON-04, con el mismo ID | Sí |
| Reglas de RF-DON-04 | RN-07 y RN-08, sin cambios | Sí |
| Escenarios nuevos | ESC-DON-41 (etiquetas `@RF-DON-04 @RN-07 @RN-08`) | Sí |
| Escenarios existentes | ESC-DON-01 a 40 intactos | Sí |
| Otros requisitos | Intactos | Sí |
| Tabla de pendientes | Se quitó la fila de la recogida parcial | Sí |
| `traceability.csv` | Solo cambió la fila de RF-DON-04 | Sí |
| `audit_rtm.py` | **0 errores**, 17 avisos (los mismos de antes) y 41 escenarios | Sí |
| `git diff --stat` | `requirements.md` (+4/−6), `scenarios.feature` (+9), `traceability.csv` (+1/−1); `domain.md` cambió en el paso 1 | Sí |
| Fuera de alcance | Lo esperado, más un punto nuevo: **RES y DON registran el mismo faltante**, RES frente a la reserva y DON en el lote. Hay que garantizar que sea el mismo valor en la misma transacción | **Más de lo esperado** |

**Comparación con el caso 1:** con las correcciones de la v2 (alcanzabilidad, sin reglas por analogía, número libre), la ejecución coincidió con lo esperado en todos los puntos de edición. La única diferencia fue un hallazgo adicional fuera de alcance.

## Reporte de la Skill

```markdown
## spec-writer — 30-nov-2026 — P-DON-05 punto 1, opción B (faltante)
- Entrada: cambio en domain.md por su dueña (no hay domain-modeler)
- Esperado: modificar RF-DON-04; nuevo ESC-DON-41; resto intacto; reglas sin cambio
- Observado: modificado RF-DON-04; nuevo ESC-DON-41; resto intacto; reglas sin cambio
- Diferencias esperado vs. observado: ninguna en la edición; un hallazgo adicional fuera de alcance
- Casos inalcanzables (sin escenario): ninguno
- Fuera de alcance: David (CUM): indicadores con faltante aparte y carga de InventarioConsumido (P-DON-04) · Jose (RES): faltante registrado en RES y en DON, mismo valor en la misma transacción
- audit_rtm.py: 0 errores, 17 avisos
```
