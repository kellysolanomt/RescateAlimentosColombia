# Sesión y selección de organización en modo IAM

Implementación incremental, 2026-12-07. Configurar `AUTENTICACION=iam` para que RES/CUM consuman el Actor real de IAM. Para producción, además `ENTORNO=produccion`, PostgreSQL y `IAM_JWT_KEY` exportada al proceso (mínimo 32 bytes; usar valor aleatorio); el arranque rechaza modo fake. La variable IAM_JWT_KEY se lee del entorno del proceso: escribirla en .env no implica que Docker Compose la propague. La configuración compartida de despliegue debe coordinarse en otro cambio; no se modificó aquí.

1. Crear usuario por POST /iam/usuarios e iniciar sesión por POST /iam/sesiones.
2. En operaciones de organización: `Authorization: Bearer <accessToken>` y `X-Organizacion-Id: <UUID>` del contexto en que se actúa. Seleccionar ID no concede acceso: se comprueban usuario activo, membresía activa y perfil desde IAM. La cabecera no permite declarar usuario ni rol.
3. Administrador global que consulta auditoría: mismo Bearer y omitir X-Organizacion-Id. No requiere organización/membresía de administrador. Si selecciona una, actúa como representante ordinario de esa organización y debe tener membresía.
4. X-Actor-Usuario/Organizacion/Perfil no se consumen en modo IAM. Token ausente/revocado/expirado: 401; sin organización para usuario ordinario: 422; organización ajena o membresía inactiva: 403. Organizaciones Pendiente/Suspendida pueden resolver identidad pero PUBLICAR/RESERVAR devuelven denegación vigente.

La clave efímera local sirve solo para pruebas/desarrollo en un proceso: reiniciar sin clave persistente invalida sus JWT. No enviar claves/tokens a bitácoras ni argumentos.

## Alcance validado

Reserva HTTP con sesión/membresía reales y **inventario fake explícito** (DON real no existe en esta base), suspensión confirmada bloquea reserva posterior sin nueva asignación; CUM prevalidación por reglas como donante y consulta de ReservaCreada auditada como administrador; revocación, expiración exacta y perfil falso. ResolverActor contra PostgreSQL refleja baja de membresía posterior al token.

Actualización candidata del contrato T003, pendiente de revisión de Jose: REGISTRAR_RECOGIDA sigue NO_DISPONIBLE mientras RES no aporte receptora_id desde la reserva. Con ese dato, IAM evalúa donante y receptora verificados; CONFIRMAR_RECEPCION admite representante activo de receptora Verificada/Suspendida, conservando controles de titularidad y estado Recogida en RES. No se ha probado el flujo completo de recogida/recepción, ni prevalidación con Gemini real, ni carrera entre autorización y operación. PUBLICAR está probado como puerto y autorización de CUM; el endpoint DON real se validó aparte en PL-IAM-20. El modo fake conserva las pruebas previas y no se permite en producción. Los responsables de otros contextos deben exportar su OpenAPI integrado si requieren documentar las cabeceras nuevas.
