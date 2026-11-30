# Caso 1 — Cantidad no entregada en una recogida parcial (P-DON-05, opción A)

Fecha: 30-nov-2026 · Contexto: DON · Ejecutado por: Kelly con Claude Code (Claude Opus 5.5) · Bitácora: PL-DON-06

## Entrada

- **Tipo:** descripción del cambio. `domain-modeler` (Yeiner) todavía no existe, así que no hay informe de impacto.
- **Cambio:** «En una recogida parcial, la cantidad no entregada vuelve al disponible si el lote sigue elegible; si está `Cerrado`, vuelve sin ofrecerse; si está `Vencido` o `Retirado`, pasa a no aprovechada».
- **Estado de la decisión:** pendiente con Jose (P-DON-05). Por eso se trabaja sobre una **copia** en `caso-1/`; los archivos reales de `docs/specs/donations-inventory/` no se tocan.
- **Archivos base:** `requirements.md`, `scenarios.feature` y `traceability.csv` de DON, versión del 30-nov-2026.

## Salida esperada (escrita antes de ejecutar la Skill)

| Qué | Esperado |
|---|---|
| Requisito modificado | Solo **RF-DON-04** (consumir inventario): su enunciado agrega el destino de la cantidad no entregada y se elimina su nota de pendiente. Conserva el ID |
| Reglas de RF-DON-04 | Sin cambios: RN-07 y RN-08. No se agrega ninguna regla nueva |
| Escenarios nuevos | **ESC-DON-41, 42 y 43**, los siguientes números libres: lote elegible, lote `Cerrado` y lote `Vencido` |
| Escenarios existentes | ESC-DON-01 a 40 intactos, sin renumerar |
| Otros requisitos | RF-DON-01 a 03, 05 a 09 y los NFR intactos |
| Tabla de pendientes de `requirements.md` | Se quita la fila de la recogida parcial |
| `traceability.csv` | Solo cambia la fila de RF-DON-04 |
| `audit_rtm.py` sobre la copia | 0 errores |
| Fuera de alcance | RES: confirmar la opción A con Jose. `domain.md`: actualizar I-LOT-9 (le corresponde al dueño del dominio, no a `spec-writer`) |

## Ejecución (razonamiento paso a paso)

1. **Delimitación.** Cambia el destino de `cantidad − cantidadConsumida` cuando RES consume una asignación con una entrega parcial. Contexto: DON, con efecto en el contrato con RES.
2. **Ambigüedad detectada antes de editar.** `domain.md` §3.4 advierte que la opción A **ofrece unidades que no existen** si el faltante fue porque el donante no tenía las unidades, y propone registrar el **motivo** del faltante como mitigación. El cambio de entrada no incluye esa mitigación. Como el caso pide aplicar la opción A tal cual, se aplica sin el motivo y se reporta el riesgo. No se inventa un campo «motivo».
3. **Requisitos afectados.**
   - **RF-DON-04:** su enunciado no dice qué pasa con la diferencia y tiene una nota de pendiente que el cambio resuelve. → Se modifica.
   - **RF-DON-03 (liberar):** se parece, porque también devuelve unidades según el estado del lote, pero trata de reservas canceladas o expiradas, no de recogidas. → No cambia.
   - **RF-DON-02, RF-DON-05 a 09 y los NFR:** no dependen del destino de la diferencia. → No cambian.
4. **Reglas.**
   - Se consideró agregar **RN-04** a RF-DON-04, porque su lógica es parecida («libera inventario si el lote continúa siendo elegible»). **Se descartó:** RN-04 habla de reservas **expiradas**, y aplicarla a una recogida parcial sería estirar la regla por analogía.
   - Se agregó **RN-05** («la recolección y entrega deben respetar los plazos y condiciones definidos»), porque los escenarios nuevos dependen del plazo de aprovechamiento del lote, lo mismo que RF-DON-02 ya usa para la elegibilidad.
5. **Escenarios.**
   - Los escenarios nuevos son **ESC-DON-41** (lote elegible y `Agotado` → vuelve a `Publicado`), **ESC-DON-42** (lote `Cerrado` → la cantidad vuelve al disponible sin ofrecerse) y **ESC-DON-43** (lote `Vencido` → no aprovechada).
   - El estado `Retirado` no tiene escenario, porque el retiro es `Posterior` (RF-DON-08) y en el MVP ningún lote llega a ese estado. Queda cubierto por la misma regla que `Vencido`.
   - ESC-DON-18 a 20 siguen siendo ciertos y no cambian.
6. **Hallazgo en `domain.md` que no estaba en la salida esperada.** Con la fórmula de I-LOT-5 (`disponible = total − comprometidas − consumidas − no aprovechada`), una asignación `Consumida` con `cantidadConsumida = 10` de 30 **ya devuelve** las 20 al disponible de forma implícita. Entonces la opción A es lo que la fórmula hace por defecto. La opción B, en cambio, exigiría sumar las 20 a la cantidad no aprovechada. Y para un lote `Vencido`, la fórmula devolvería las 20 al disponible si una regla explícita no las pasa a no aprovechada, como hace I-LOT-8 con las liberaciones. → Hay que actualizar `domain.md` (I-LOT-9 y la tabla de P-DON-05 de §3.4) para que lo diga explícitamente. Está **fuera del alcance de `spec-writer`**, así que se reporta.

## Salida observada — primera ejecución (Skill v1)

Copia candidata en `caso-1/`.

| Qué | Observado | ¿Igual a lo esperado? |
|---|---|---|
| Requisito modificado | Solo RF-DON-04: enunciado nuevo con tres ramas (elegible, `Cerrado`, `Vencido`/`Retirado`); se eliminó la nota de pendiente; conserva el ID | Sí |
| Reglas de RF-DON-04 | RN-05, RN-07 y RN-08: **se agregó RN-05** | **No.** Se esperaba que las reglas no cambiaran, pero los escenarios nuevos ejercitan el plazo (paso 4) |
| Escenarios nuevos | ESC-DON-41, 42 y 43 | Sí |
| Escenarios existentes, otros requisitos y tabla de pendientes | Intactos, salvo la fila de la recogida parcial, que se quitó | Sí |
| `traceability.csv` | Solo cambió la fila de RF-DON-04 | Sí |
| `audit_rtm.py` sobre la copia | **0 errores**, 3 avisos `REGLA_NO_CUBIERTA` (RN-01, RN-06 y RN-11, que cubren otros contextos) y 43 escenarios | Sí |
| Fuera de alcance | RES (Jose): confirmar la opción A y el motivo del faltante. `domain.md`: I-LOT-9 e I-LOT-5 (paso 6) | Más de lo esperado: el paso 6 no estaba previsto |

Comprobación de que la base no cambió: `git status` no muestra cambios en `docs/specs/donations-inventory/`, y `audit_rtm.py` sobre el repositorio real sigue en 0 errores.

## Defecto detectado en la revisión (no lo detectó `audit_rtm.py`)

Al releer los escenarios nuevos contra la máquina de estados de `domain.md` y el contrato de RES, **ESC-DON-42 (lote `Cerrado`) y ESC-DON-43 (lote `Vencido`) describen situaciones que no pueden ocurrir**:

- RES solo registra una recogida si la reserva está **vigente** (RF-RES-04; `domain.md` de RES: «una reserva que alcanza su vencimiento ya no admite recogida»).
- `venceEn` de la reserva no supera el plazo de aprovechamiento, que a su vez no supera la fecha límite (I-LOT-3; contrato con RES).
- Por lo tanto, cuando se consume una asignación, el lote **siempre está elegible**. Las ramas `Cerrado`, `Vencido` y `Retirado` del cambio de entrada solo aplican a **liberar** (RF-DON-03), no a **consumir**.

**Causa:** la Skill v1 aplicó el cambio de entrada literalmente, y la entrada copiaba la estructura de RF-DON-03, que sí es alcanzable para liberar. La v1 no tenía un paso para comprobar la alcanzabilidad, y `audit_rtm.py` valida IDs y etiquetas, no si el comportamiento puede ocurrir. **Tipo:** alucinación por analogía y sobreespecificación.

## Salida observada — segunda ejecución (Skill v2, corregida)

| Qué | Observado |
|---|---|
| RF-DON-04 | Una sola regla: la cantidad no entregada vuelve al disponible y el lote pasa de `Agotado` a `Publicado` si corresponde. Se explica por qué las otras ramas no ocurren. Conserva el ID |
| Reglas | RN-05, RN-07 y RN-08 |
| Escenarios nuevos | **Solo ESC-DON-41**. ESC-DON-42 y 43 se descartaron antes de publicarse, así que nunca formaron parte de la especificación vigente |
| Casos inalcanzables reportados | `Cerrado`, `Vencido` y `Retirado` al consumir, por RF-RES-04 y `venceEn` ≤ plazo de aprovechamiento |
| `audit_rtm.py` sobre la copia | **0 errores**, 3 avisos esperados y 41 escenarios |
| Base real | Intacta, con 0 errores |

## Reporte de la Skill

```markdown
## spec-writer — 30-nov-2026 — P-DON-05 opción A (copia candidata)
- Entrada: descripción del cambio (no hay informe de domain-modeler)
- Esperado: modificar RF-DON-04; nuevos ESC-DON-41..43; resto intacto; reglas sin cambio
- Observado (v2): modificado RF-DON-04 (reglas + RN-05); nuevo ESC-DON-41; resto intacto
- Diferencias esperado vs. observado: se agregó RN-05; 42 y 43 descartados por inalcanzables
- Casos inalcanzables (sin escenario): consumir en Cerrado/Vencido/Retirado: RF-RES-04 + venceEn ≤ plazo
- Fuera de alcance: Jose (RES): confirmar la opción A y el motivo del faltante · Kelly (domain.md): I-LOT-9 y la interacción con I-LOT-5
- audit_rtm.py: 0 errores, 3 avisos (copia) · base: 0 errores, 17 avisos
```

Insumo para `bdd-validator` (Jose): base = `docs/specs/donations-inventory/`; candidata = `caso-1/`.
