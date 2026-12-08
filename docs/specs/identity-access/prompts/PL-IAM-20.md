# PL-IAM-20 — Contraste de IAM con inventario real de DON

2026-12-08 · Yeiner · Codex · GPT-6 (variante no expuesta).

Continuación de la conversación del equipo compartida por Yeiner (PL-IAM-19). La rama de Kelly ya incluía los cambios de preparación de pruebas IAM propuestos; no se reescribieron ni se publicaron duplicados.

Base de validación: origin/feature/donations-inventory-sdd 823c351 + corrección IAM 8aec9f7 aplicada en un worktree aislado (commit local ce953d6). No se modificó ni fusionó la rama de Kelly.

Se revisaron los fixtures publicar_lote/lote_del_donante de tests/conftest.py y las dos carpetas de pruebas IAM adaptadas. Preparan el lote tras create_app por POST /donaciones, leen saldo por GET /lotes/propios, usan unidad admitida y permiten cabeceras Bearer + X-Organizacion-Id. Se conserva la afirmación de inventario intacto; la aserción de outbox excluye LotePublicado de DON al comprobar ausencia de un evento IAM de verificación. No importar repositorios internos de DON.

Comando real en contenedor Linux con PostgreSQL 16: `python -m pytest tests/identity_access --strict-markers -q -p no:cacheprovider --tb=short`.

Resultado: **101 passed**, sin omisiones. Es la suite IAM, no la suite completa combinada. Incluye los cinco BDD, sesiones, controles administrativos, nuevas regresiones de UUID/solicitante, resolución SQL y reserva por HTTP con inventario real. El resultado completo 229 passed de PL-IAM-19 corresponde a develop + correcciones IAM antes de incorporar DON; no sumar ambos resultados ni llamarlos flujo completo.

Esto valida la adaptación que Kelly ya tiene para IAM y permite expresar conformidad técnica con la opción 1, sin cambiar código de otros dueños. T003 permanece pendiente: las pruebas no acreditan recogida/recepción con IAM real. Timeout de shared y propuesta de despliegue siguen fuera de este incremento. Ninguna clave Gemini se recibió ni probó aquí.
