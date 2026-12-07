# Administración inicial de IAM

Fecha: 2026-12-07. Base: cb9542d. Propuesta de Yeiner autorizada para implementación y revisión por Kelly, no acuerdo de todos los contextos.

## Análisis previo

RF-IAM-01 impide privilegios por autorregistro. El comando local habilita una cuenta Activa previamente registrada; no cambia correo, contraseña ni sesiones. Requiere DATABASE_URL de PostgreSQL y migraciones aplicadas. No se publica ruta HTTP. Una transacción bloquea la tabla de usuarios frente a otra inicialización, comprueba ausencia de cualquier administrador (también inactivo), registra un marcador único durable y habilita la cuenta. Una repetición nunca concede un segundo administrador ni reabre la inicialización si luego se deshabilita al primero. Cuenta inexistente/inactiva y error de persistencia revierten todo. No imprime credenciales, URL de BD ni excepciones SQL.

Impacto: RF-IAM-01/ESC-IAM-03 y RF-IAM-03, repositorio de identidad y nueva migración 003 del esquema iam. No modificar migraciones aplicadas, contratos shared ni otros contextos. Pruebas SQL: repetición, cuenta inactiva/ausente, rollback y competencia entre dos candidatos. Comando probado sin consola interactiva; el operador usa la credencial de su cuenta registrada y el acceso local de administración de la BD.

## Siguiente incremento: representantes

Propuesta: administrador activo ajeno asigna una membresía con motivo y referencias a identidad/representación revisadas; el perfil se deriva de la organización, sin autorregistro ni autoasignación. Registrar actor, usuario representado, instante y versión atómicamente. Mantener separado de verificar la organización: ser representante no habilita PUBLICAR/RESERVAR mientras no esté Verificada. Implementación y contrato HTTP de esa asignación siguen pendientes; no declarar T002 completo con solo el comando.

## Gates

Especificación y análisis de este incremento previos al código. Sin frameworks en application: el adaptador SQL implementa el puerto de inicialización. Sin cambios a RF existentes, eventos de membresía ni consolidada. No certifica recuperación de contraseña, alta de administradores adicionales ni continuidad de reservas suspendidas.
