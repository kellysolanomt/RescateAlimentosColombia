# PL-IAM-11 — Revisión de PR y reglas administrativas

Fecha: 2026-12-06. Codex, GPT-6 (variante no expuesta).

Solicitud literal: «Si falta algun PR por validar y aprobar hazlo, y sigamos con el trabajo».

Reformulación aplicada: revisar los HEAD actuales antes de aprobar, validar integración en copia aislada y continuar por un incremento de IAM que no cierre decisiones del equipo. No se presenta esta reformulación como otra solicitud literal ni como exportación de OpenCode.

## Revisiones realizadas

PR #12 HEAD 997ec570: aprobado tras contraste y pruebas. PR #13 HEAD c527340: solicitud de corrección en la afirmación de cumplimiento completo de NFR-CUM-01; el límite del extractor no acredita toda la petición, sus percentiles ni disponibilidad.

Copia de revisión: develop ba424fc más #12 y los tres archivos de código/prueba de #13. 128 pruebas pasan con PostgreSQL 16, Ruff correcto, guard 0 violaciones/4 avisos. Los avisos SQL de CUM usan solo la constante _COLUMNAS. El conflicto del registro de revisión humana se combinó únicamente en la copia, conservando bloques DON y CUM; ninguna rama ajena se editó ni se hizo merge remoto.

## Incremento IAM

Pruebas primero: fallo esperado de importación por módulo inexistente. Después se implementó un núcleo puro de Organización, Evidencia, Membresía y Decisión: tres criterios de receptora, dos de donante con representación vinculada, administrador activo ajeno, motivo y evidencia referenciada, control de versión, rechazo/reenvío y suspensión. Las funciones devuelven nuevas instancias y una decisión; todavía no persisten ni publican eventos.

Validación de la rama IAM: 96 pruebas pasan con PostgreSQL, Ruff/formato correctos y guard 0 violaciones/2 avisos de base; editor sin errores. Son 15 nuevos casos de dominio, no 15 escenarios HTTP ni pruebas de persistencia del expediente. El aprovisionamiento administrativo y las políticas de suspensión sobre operaciones existentes siguen pendientes.

No hubo revisión humana independiente del nuevo núcleo en esta iteración; no se fabricó una entrada RH atribuyéndola al equipo.
