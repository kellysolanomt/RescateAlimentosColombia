---
name: rtm-auditor
description: Audita la consistencia de la Matriz de Trazabilidad (RTM) de RescateAlimentos contra requirements.md y los .feature de cada contexto, y propone o aplica su actualización tras un cambio. Úsala al cerrar un cambio de dominio o de requisitos, antes de un PR a main y antes de generar el tag de entrega.
---

# rtm-auditor

Último eslabón de la cadena de cambio (`../README.md`): recibe la especificación ya modificada y comprueba que la RTM la refleje, sin reescribir lo que no cambió.

## Entradas

- `docs/specs/<contexto>/requirements.md`, `*.feature` y `traceability.csv` de cada contexto.
- `docs/specs/rtm.csv` (consolidada) y las reglas `RN-NN` de `docs/plan/propuesta.md` §7.
- Opcional: el informe de impacto de `domain-modeler` o la descripción del cambio, con los IDs afectados.

## Procedimiento

1. **Auditoría determinista.** Ejecuta desde la raíz del repositorio:

   ```bash
   python .opencode/skills/rtm-auditor/scripts/audit_rtm.py
   ```

   No reproduzcas a mano estas comprobaciones: el script es la fuente de verdad para IDs, etiquetas, columnas y coincidencias. Si no puedes ejecutarlo, dilo y detente; no inventes un reporte.

2. **Corrige por la causa raíz, en este orden:** `ESC_DUPLICADO` y `ESCENARIO_SIN_ID` → `ETIQUETA_HUERFANA` y `ESCENARIO_SIN_REQUISITO` → `REQUISITO_SIN_ESCENARIO` → errores `RTM_*`. Un ID de escenario duplicado provoca errores `RTM_ESCENARIO_*` en cascada que desaparecen al corregirlo. Vuelve a ejecutar el script después de cada grupo.

3. **Revisión semántica** (lo que el script no puede ver). Para cada requisito afectado por el cambio, o para todos si no hay cambio:
   - la `descripcion` de la fila dice lo mismo que el título del requisito;
   - cada escenario etiquetado **verifica de verdad** el requisito: tiene un `Entonces` observable relacionado con el enunciado, no solo la etiqueta;
   - cada `RN-NN` del requisito tiene al menos un paso que la ejercite (los avisos `REGLA_SIN_ESCENARIO` se resuelven agregando el paso o quitando la regla, justificándolo);
   - los NFR tienen escenarios con números (P95/P99, RPS, %, tiempo de recuperación).

4. **Cambio de entrada.** Si recibiste un informe de impacto, confirma que cada ID que marca como afectado cambió en `requirements.md`, en el `.feature` y en `traceability.csv`, y que los IDs que no se tocaron siguen iguales. Un ID existente nunca se renumera.

5. **Actualización.**
   - En la carpeta de tu contexto, aplica las correcciones.
   - En la carpeta de otro contexto, **no edites**: entrega la corrección propuesta a su dueño (`AGENTS.md` §2).
   - `docs/specs/rtm.csv` solo la regenera quien consolida la RTM, con `--write`, y el script se niega si quedan errores.

6. **Reporte** con este formato:

   ```markdown
   ## Auditoría RTM — <fecha> — <cambio o "revisión general">
   - Script: N errores, M avisos (antes) → 0 errores, K avisos (después)
   - Corregido: <ID>: <qué y en qué archivo>
   - Propuesto a otros contextos: <contexto/dueño>: <ID>: <corrección>
   - Revisión semántica: <hallazgos o "sin hallazgos">
   - Avisos aceptados y por qué: <…>
   ```

## Restricciones

- No crees IDs para tapar un hueco: si falta un requisito o un escenario, repórtalo.
- No marques nada como resuelto sin una ejecución del script que lo confirme.
- Registra en la bitácora del contexto (`PL-<CTX>-NN`) toda iteración en la que la IA haya propuesto una corrección equivocada.

## Validación de la Skill

Casos y correcciones en `evidence/`.
