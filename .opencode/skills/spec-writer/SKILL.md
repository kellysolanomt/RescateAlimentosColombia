---
name: spec-writer
description: Actualiza de forma incremental los requisitos (RF/NFR) y los escenarios Gherkin de un contexto de RescateAlimentos ante un cambio de regla, de alcance o de dominio, conservando los IDs existentes y sin tocar lo que no cambia. Úsala después de domain-modeler y antes de bdd-validator y rtm-auditor.
---

# spec-writer

Segundo eslabón de la cadena de cambio (`../README.md`): `domain-modeler` → **`spec-writer`** → `bdd-validator` → `rtm-auditor`. No genera especificaciones desde cero: recibe un cambio y lo propaga a los archivos existentes con la mínima edición posible.

## Entradas

- **El cambio:** el informe de impacto de `domain-modeler` (agregados, términos, requisitos y escenarios afectados) o, si no existe, una descripción del cambio en una o dos frases. Registra cuál de los dos recibiste.
- `docs/specs/<contexto>/requirements.md`, `scenarios.feature` y `traceability.csv` del contexto afectado.
- Las reglas `RN-NN` vigentes de `docs/plan/propuesta.md` §7.
- `docs/specs/<contexto>/domain.md` del contexto, **solo para leer**: estados, transiciones, invariantes y contratos. Sirve para comprobar si el cambio es alcanzable y si choca con una invariante.
- Opcional: una ruta de **copia de trabajo** si el cambio todavía no está decidido. En ese caso se edita solo la copia (ver Restricciones).

## Procedimiento

1. **Delimita el cambio.** Escribe en una línea qué comportamiento cambia y en qué contexto. Si el cambio es ambiguo (más de una lectura razonable) o contradice algo que ya está en las fuentes, detente y pregunta antes de editar.
2. **Escribe la salida esperada antes de editar:** qué IDs se modifican, qué IDs nuevos se crean y qué queda intacto. Es la línea base contra la que se compara el resultado.
3. **Localiza lo afectado**, razonando paso a paso por requisito:
   - requisitos cuyo enunciado, reglas o criterios cambian;
   - escenarios cuyo `Entonces` deja de ser cierto;
   - comportamientos nuevos que necesitan escenario;
   - pendientes del requisito que el cambio resuelve.

   Lista también lo que **no** cambia y por qué.
4. **Comprueba la alcanzabilidad contra `domain.md`** antes de escribir un escenario. Para cada estado o caso que mencione el cambio, verifica con la máquina de estados, las invariantes y los contratos (incluidos los de otros contextos) que pueda ocurrir de verdad. Si no puede ocurrir, no le escribas escenario: repórtalo como «caso inalcanzable» con la regla que lo impide. Revisa también si el cambio contradice una invariante o si una fórmula ya lo implica, y repórtalo a `domain-modeler` o al dueño del dominio sin editar `domain.md`. Comprueba, por último, que cada término del lenguaje ubicuo que uses en un enunciado o escenario (por ejemplo «elegible» o «vigente») cumpla su definición en `domain.md` para el estado del que hablas.
5. **Edita lo mínimo:**
   - un requisito existente conserva su ID; se reescribe solo la parte afectada;
   - un escenario existente conserva su `@ESC-<CTX>-NN`;
   - lo nuevo recibe el **siguiente número libre**, es decir, uno que nunca se haya usado en la especificación vigente, y su prioridad `MVP` o `Posterior`;
   - actualiza la tabla resumen, los criterios de aceptación y la fila del requisito en `traceability.csv` para que coincidan.
6. **Verifica con herramientas y luego con criterio.**
   - Ejecuta `python .opencode/skills/rtm-auditor/scripts/audit_rtm.py` (o, sobre una copia, con `--root` apuntando a ella) y no des el cambio por terminado si hay errores.
   - Después relee cada escenario nuevo contra el paso 4. **0 errores del script no garantiza que el escenario tenga sentido**: el script valida IDs y etiquetas, no si el comportamiento puede ocurrir.
7. **Entrega el reporte** a `bdd-validator` y `rtm-auditor`, con este formato:

   ```markdown
   ## spec-writer — <fecha> — <cambio>
   - Entrada: informe de impacto | descripción del cambio
   - Esperado: <IDs modificados, nuevos e intactos>
   - Observado: <IDs modificados, nuevos e intactos>
   - Diferencias esperado vs. observado: <…>
   - Casos inalcanzables (sin escenario): <caso>: <regla que lo impide>
   - Fuera de alcance (para otro contexto o Skill): <dueño>: <qué>
   - audit_rtm.py: N errores, M avisos
   ```

## Restricciones

- **Nunca** renumeres, reutilices ni borres un ID. Un requisito que deja de aplicar se marca `Posterior` o se explica, no se elimina.
- No agregues una regla a un requisito **por analogía**: solo si el texto de la regla cubre ese comportamiento y al menos un escenario la ejercita.
- Solo etiqueta reglas que existan en `propuesta.md` §7. Una regla candidata no se etiqueta, y tampoco se menciona dentro de la línea `**Reglas:**`, porque `audit_rtm.py` la leería como regla declarada.
- No escribas escenarios para comportamiento pendiente de decisión: lístalo como pendiente.
- No inventes cifras, normas ni reglas. Si el cambio necesita un dato que las fuentes no tienen, márcalo `[PENDIENTE]`.
- No edites la carpeta de otro contexto (`AGENTS.md` §2): entrega la corrección propuesta a su dueño.
- Si el cambio no está decidido, trabaja solo sobre la copia indicada y no toques los archivos reales.
- Registra en la bitácora del contexto (`PL-<CTX>-NN`) cada ejecución en que la Skill haya propuesto algo incorrecto.

## Validación de la Skill

Casos y correcciones en `evidence/`.
