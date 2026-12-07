# Administración inicial de IAM

Fecha: 2026-12-07. Base: cb9542d. Propuesta de Yeiner autorizada para implementación y revisión por Kelly, no acuerdo de todos los contextos.

## Análisis previo

RF-IAM-01 impide privilegios por autorregistro. El comando local habilita una cuenta Activa previamente registrada; no cambia correo, contraseña ni sesiones. Requiere DATABASE_URL de PostgreSQL y migraciones aplicadas. No se publica ruta HTTP. Una transacción bloquea la tabla de usuarios frente a otra inicialización, comprueba ausencia de cualquier administrador (también inactivo), registra un marcador único durable y habilita la cuenta. Una repetición nunca concede un segundo administrador ni reabre la inicialización si luego se deshabilita al primero. Cuenta inexistente/inactiva y error de persistencia revierten todo. No imprime credenciales, URL de BD ni excepciones SQL.

Impacto: RF-IAM-01/ESC-IAM-03 y RF-IAM-03, repositorio de identidad y nueva migración 003 del esquema iam. No modificar migraciones aplicadas, contratos shared ni otros contextos. Pruebas SQL: repetición, cuenta inactiva/ausente, rollback y competencia entre dos candidatos. Comando probado sin consola interactiva; el operador usa la credencial de su cuenta registrada y el acceso local de administración de la BD.

## Siguiente incremento: representantes

Propuesta: administrador activo ajeno asigna una membresía con motivo y referencias a identidad/representación revisadas; el perfil se deriva de la organización, sin autorregistro ni autoasignación. Registrar actor, usuario representado, instante y versión atómicamente. Mantener separado de verificar la organización: ser representante no habilita PUBLICAR/RESERVAR mientras no esté Verificada. Implementación y contrato HTTP de esa asignación siguen pendientes; no declarar T002 completo con solo el comando.

## Gates

## Contrato previo del alta de representante

`POST /iam/organizaciones/{id}/representantes`: sesión válida de administrador global activo ajeno; cuerpo estricto usuarioId, versionEsperada (entero positivo), motivo no vacío y exactamente dos evidenciaIds distintos. Devuelve 201 con la organización y su nueva versión; no concede rol administrador ni decide verificación. La organización debe estar Pendiente o Verificada; rechazar duplicado incluso si la membresía existente está inactiva (reactivación fuera de alcance). Usuario representado Activo y distinto del administrador. El perfil de membresía se deriva de la organización, nunca del cuerpo.

Para ambos perfiles, exigir evidencia de IDENTIDAD y de REPRESENTACION del usuario exacto, Aceptadas y revisadas por administrador ajeno (revisada_por presente, distinto del representado y sin membresía en la organización). Es una política de representación propuesta por IAM, no extender ESAL a donantes ni afirmar suficiencia jurídica de documentos. Se adjunta evidencia desde la ruta administrativa existente antes de asignar la membresía. Estado no cambia; aumentar versión y persistir membresía, motivo, actor, usuario, instante y referencias en una sola UoW. No emitir un evento nuevo al catálogo compartido; auditoría local durable, integración CUM de cambios de membresía sigue Posterior.

Pruebas previas: administrador/no administrador/conflicto, faltantes y referencias ajenas, duplicado/versión, rollback de auditoría, escritura SQL y flujo HTTP de cuenta sin membresía a representante. IDs nuevos ESC-IAM-40/41 dentro RF-IAM-01. Este contrato resuelve la propuesta local T002 para revisión, sin acordar T003 con RES.

Especificación y análisis de este incremento previos al código. Sin frameworks en application: el adaptador SQL implementa el puerto de inicialización. Sin cambios a RF existentes, eventos de membresía ni consolidada. No certifica recuperación de contraseña, alta de administradores adicionales ni continuidad de reservas suspendidas.
