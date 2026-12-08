---
name: spec-to-tests
description: Convierte escenarios Gherkin de RescateAlimentos Colombia en pruebas pytest-bdd sobre los casos de uso reales, conservando RF/RN/ESC y diferenciando cobertura ejecutada de especificación documental. Úsala para implementar o revisar pruebas desde specs de un contexto, no para medir NFR ni aprobar decisiones pendientes.
---

# De especificación a pruebas ejecutables

Lee AGENTS.md, la constitución y requirements.md/scenarios.feature/traceability.csv del contexto solicitado. Trabaja en sus carpetas; no modifica especificaciones ajenas ni la RTM consolidada. El plan E2 sitúa esta Skill en skills/, no en .opencode/skills/ de E1.

## Seleccionar y contrastar

Identifica requisito MVP, ID ESC, título y pasos exactos. Contrasta con puertos/casos de uso existentes. Si falta un acuerdo de negocio, informa el comportamiento bloqueado y avanza con otros escenarios; no transforma un fake ni una sugerencia en política aprobada. Conserva las etiquetas originales en la fuente.

Enlaza con `@scenario` al archivo Gherkin original y al título exacto. No copies una versión simplificada del escenario ni uses una fixture que represente como PERMITIDO el resultado que quieres comprobar. Los pasos preparan datos sintéticos explícitos; el Cuando llama al caso de uso o adaptador real y el Entonces comprueba resultado y ausencia/presencia de efectos durables. Si el escenario exige HTTP, usa el adaptador HTTP, no atribuyas un código HTTP a una excepción pura.

Normaliza guiones a guiones bajos solo para marcas pytest (`RF-IAM-01` → `RF_IAM_01`); conserva la etiqueta original en metadatos de colección. Registra las marcas, incluyendo RN/ESC, para que `--strict-markers` funcione. No alteres IDs en specs para ajustarlos a pytest.

## Validar el comportamiento

Genera primero bindings y ejecuta la selección para comprobar ausencia de pasos/código. Una prueba roja por paso faltante acredita secuencia de trabajo, no un defecto del producto. Implementa pasos reutilizables sin mezclar relojes/usuarios entre escenarios. Controla el reloj por inyección; evita dormir para probar expiración.

Comprueba casos de borde pertinentes y que una prueba detecte una desviación concreta: por ejemplo, una expectativa de negocio equivocada en una copia temporal de la feature debe fallar. Identifica la copia como defecto sembrado deliberado, nunca como error real de la IA o revisión humana. Preserva la fuente y el runtime productivo. Vuelve a ejecutar los escenarios originales tras esa comprobación.

Para repetir el control de sensibilidad IAM: `python skills/spec-to-tests/scripts/check_iam_mutation.py`. Cambia solo una copia temporal de ESC-IAM-07 y espera un AssertionError concreto; código 0 significa que detectó el defecto sembrado, no que esa copia haya pasado. El entorno IAM_BDD_FEATURE se reserva para esa copia; las ejecuciones de cobertura normal usan la fuente versionada y no deben tener esa variable configurada.

Usa PostgreSQL cuando la afirmación involucre restricciones, concurrencia o atomicidad SQL: memoria no acredita esos efectos. Los fixtures usan formatos reales de persistencia (roles DONANTE/RECEPTORA; estado Deshabilitado). No cambies el contrato para hacer pasar la fixture.

## Salida y evidencia

Informa base Git, selección RF/ESC, comandos y salidas reales, fases anteriores al código, fallos y refinamientos. Cuenta por separado escenarios declarados, recolectados, ejecutados, fallidos y omitidos; cobertura de cinco RF no significa ejecutar todos los escenarios ni acreditar NFR. Registra la solicitud literal y distingue tu reformulación de instrucciones del usuario. Anota detecciones automáticas como tales; revisión humana pendiente no equivale a aprobación.

Para reproducir el primer caso: `uv run pytest tests/identity_access/bdd --strict-markers -q`. La [evidencia IAM](evidence/iam.md) especifica su selección y límites; léela como ejemplo, sin trasladar sus resultados a otro contexto. Ejecuta Ruff y hexagonal-guard antes del PR. Una dependencia nueva va en pyproject.toml y uv.lock, sin cerrar unilateralmente TODO de la constitución compartida.
