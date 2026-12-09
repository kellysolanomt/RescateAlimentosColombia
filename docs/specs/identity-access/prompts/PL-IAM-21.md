# PL-IAM-21 — Contrato separado para revisión de Jose

2026-12-08 · Yeiner · Codex · GPT-6 (variante no expuesta).

Entradas literales: «sigamos en lo que hace falta», «es necesario otro PR?», «no, prefiero que sean revisores distintos no?» y «ok». La respuesta más reciente establece separación de revisores: #19 seguridad para Kelly, contrato IAM–RES para Jose Anacona. Se conserva la separación; el cambio no se añadió a la rama #19.

Base 44c1208 de feature/iam-cierre-e2; rama feature/iam-res-contrato. El PR se apila sobre la rama #19 para mostrar solo contrato/política a Jose; después de fusionar #19 debe orientarse a develop. No duplicar revisiones de seguridad ni hacer merge por cuenta del asistente.

Entrada funcional: propuesta de Jose del 7-dic compartida por el usuario. Antes de recoger, receptora Suspendida bloquea registro y RES deja expirar normalmente; después de recogida, representante activo titular puede confirmar solo el cierre. Es implementación candidata para revisión conjunta, no declarar política ratificada.

Pruebas previas: 9 fallos en nuevas reglas (NO_DISPONIBLE donde se esperaba permiso/denegación; keyword receptora_id ausente), 18 casos anteriores pasan. Se añade keyword opcional a puerto/fake/IAM; referencia conserva su significado de recurso. IAM valida estado de receptora desde el dato de RES, sin leer otro contexto. Se conserva Donante Verificada en recogida como opción restrictiva para confirmar con Jose. Recepción nunca habilita nuevas reservas y membresía inactiva sigue denegada.

Fake con catálogo aplica la matriz; sin catálogo conserva modo permisivo previo, no se usa para acreditar la nueva política. El código RES no se modifica. Por tanto, registrar recogida real sigue bloqueado sin receptora_id hasta su adaptación. La recepción supone los controles de estado/titularidad que RES ya tiene; el puerto no conoce si una reserva se recogió.

Regresión final: **242 pruebas pasan con PostgreSQL**, --strict-markers, sin omisiones; Ruff/formato correctos; guard 0 violaciones/4 avisos previos. Prueba SQL confirma permiso de cierre tras suspensión, nueva reserva denegada y pérdida del permiso al desactivar membresía. RTM: 0 errores/8 avisos de consolidada pendiente; ESC-IAM-44 a 47 son documentales con pruebas pytest, no nuevos bindings pytest-bdd.

Sin flujo completo IAM–DON–RES–CUM ni medición de NFR. El control de la carrera autorización/operación y el timeout shared siguen pendientes. No hay despliegue ni uso de clave Gemini.
