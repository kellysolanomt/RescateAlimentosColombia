# Dato requerido para cerrar T003 con RES

Fuente: propuesta de Jose Anacona del 7-dic compartida por Yeiner el 8-dic. Propuesta de implementación conjunta, sin cambio unilateral a shared ni RES.

- PUBLICAR y nuevas RESERVAR continúan exigiendo organización Verificada (P-DON-01 ya está en RF-IAM-03 y RN-01).
- Receptora suspendida antes de recogida: no registrar recogida; RES deja expirar por su flujo normal. IAM no cancela ni cambia inventario.
- Alimento ya recogido: representante activo de la receptora titular puede confirmar esa recepción aunque la organización esté Suspendida, para cerrar y auditar. RES conserva controles de titularidad y estado Recogida. No habilitar nuevas reservas ni recepción de una reserva aún no recogida.

## Ajuste concreto que debe revisar Jose

El actor de REGISTRAR_RECOGIDA es el **donante**, por lo que actor.organizacion_id no identifica a la receptora suspendida. El contrato actual autorizar(actor, accion, referencia) recibe desde RES una referencia al recurso, no permite que IAM lea una reserva de otro esquema y no aporta la receptora.

Propuesta de cambio compatible de firma, por PR separado a shared: `autorizar(actor, accion, referencia=None, *, receptora_id=None)`. Para REGISTRAR_RECOGIDA, RES obtiene receptora_id de la reserva persistida (nunca del cuerpo HTTP) y lo pasa a IAM. Si falta, IAM conserva NO_DISPONIBLE en lugar de conceder permiso. IAM comprobaría membresía/perfil del donante y estado Verificada de la receptora. El tratamiento de un donante suspendido durante una reserva también debe confirmarse; no asumir que su suspensión habilita recogida.

CONFIRMAR_RECEPCION no necesita otro ID: el actor es la receptora. IAM comprobaría usuario y membresía activos con perfil RECEPTORA; admitiría Verificada/Suspendida para esa acción. RES verifica que la reserva está Recogida y pertenece a esa receptora antes de cerrarla. Rechazada/Pendiente no quedan habilitadas por esta excepción.

Cambios necesarios: protocolo y fake de autorización en PR compartido; implementación IAM y pruebas de matriz de estados; Jose adapta la llamada de recogida y comprueba que negar no mueve inventario. No se ha implementado esta ampliación ni se presenta la propuesta como acuerdo ratificado. Hasta entonces las dos acciones mantienen el bloqueo explícito en modo IAM. No es un arreglo por timeout ni depende del proveedor IA.
