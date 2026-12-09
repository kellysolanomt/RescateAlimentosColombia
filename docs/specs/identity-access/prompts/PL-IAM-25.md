# PL-IAM-25 — Aclaración de Actor para consumidores

2026-12-08 · Yeiner · Codex · GPT-6 (variante no expuesta).

Solicitud literal: «resuelve el comentario de Kellyen el PR 23».

Se consulta la revisión de Kelly sobre e496312. El cuerpo dice «Apruebo» y pide documentar el administrador global con organizacion_id vacío en contratos-frontera.md, pero el estado formal es CHANGES_REQUESTED. No se interpreta el texto como aprobación formal ni se fusiona el PR.

Se contrasta la definición Actor con ResolverActor y ADR-006: administrador sin selección devuelve identificador vacío; usuario no administrador sin selección recibe 422; una selección explícita requiere membresía activa. Se añade esa aclaración a la documentación común, junto al guard de perfil previo a cualquier consulta UUID y la separación entre rol global y titularidad del recurso.

Cambio documental únicamente: no se altera el protocolo, no se incorporan reglas del PR #20 ni se modifican consumidores. Verificación: diff sin errores de whitespace y diagnóstico del documento. Se solicita nueva revisión a Kelly después de subir el commit; no se sustituye su decisión.
