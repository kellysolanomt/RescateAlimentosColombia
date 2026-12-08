# PL-IAM-19 — Revisión del equipo y correcciones posteriores al merge

2026-12-08 · Yeiner · Codex · GPT-6 (variante no expuesta).

Entrada del usuario: conversación del equipo del 7-dic sobre suspensión, adaptación de pruebas a DON, PR #13/#15/#18 y revisión de IAM. Se conserva aquí el resumen operativo; no se fabrica una transcripción de sus compañeros como prompt escrito por Yeiner.

Reformulación del asistente: sincronizar develop, revisar PR asignados, reproducir hallazgos publicados en #16 y corregir IAM en una rama nueva. Mantener separados el contrato compartido que requiere RES, la rama de DON y el timeout de shared.

Base 72b658f (PR #16 y #17 fusionados). PR #13 ya fusionado con la corrección NFR; PR #15 sigue en af8487c con cambios de Kelly pendientes (diagrama DON inválido/referencias RH). No aprobarlo. PR #18 (7c75113): revisión aislada, estructura válida; script base 0 hallazgos/1 aviso histórico, siembra 9 hallazgos/7 avisos incluidos el previo. Aprobación publicada con límites, sin ejecutar suite del producto por esa Skill. Los archivos sembrados solo están en revision-pr18, no en la rama del producto.

Reproducción de IAM: 3 pruebas rojas (solicitante acepta evidencia propia; PUBLICAR/RESERVAR del administrador consultan UUID vacío). Se corrigió la validación de perfil antes del SQL; solicitante_id se asigna desde sesión y persiste con migración 005, con backfill desde SolicitudCreada. Se prohíbe al solicitante revisar, decidir y asignar representación propia incluso sin membresía. Prueba SQL adicional acredita recarga del solicitante. Sin reescribir migraciones aplicadas.

Cambios menores: límite HTTP de contraseña 1024 antes de hash con prueba; aviso de clave efímera sin valor de clave; bootstrap registra tipo de excepción sin mensaje ni URL; enlace PL-IAM-16 corregido. Lecturas FOR UPDATE siguen como observación pendiente; no introducir una refactorización de bloqueo sin probar concurrencia aparte.

Resultado: 229 pruebas pasan con PostgreSQL y --strict-markers; Ruff/formato correctos, guard 0 violaciones/4 avisos conocidos. RTM 0 errores/6 avisos de consolidada, por RF-IAM-01/03/04; esa matriz la integra su responsable.

Suspensión: propuesta precisa en propuesta-recogida-recepcion.md. Se necesita receptora_id desde la reserva de RES al registrar recogida; hoy referencia identifica recurso y no autoriza leer otro esquema. La ampliación del puerto/fake va en PR compartido con Jose, no se finge implementada ni aprobada. PUBLICAR continúa exigiendo Donante Verificada, como ya dice RF-IAM-03.

DON: la rama 823c351 de Kelly ya contiene adaptación de ambos módulos de pruebas IAM con publicar_lote/lote_del_donante y Bearer. Requiere validación conjunta en copia aislada; no importar esos fixtures a develop sin su implementación. No se hizo despliegue ni cambio del timeout global.
