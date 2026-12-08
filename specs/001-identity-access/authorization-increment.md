# Incremento de autorización vigente

Fecha: 2026-12-07. Especificación previa del siguiente incremento, no cierre del flujo Spec Kit completo.

## Alcance y análisis

Implementar el puerto existente para PUBLICAR, RESERVAR y ADMINISTRAR desde RF-IAM-03/05, sin modificar el contrato compartido. Leer usuario y organización en una unidad de trabajo nueva por evaluación: no confiar en el perfil declarado por Actor ni conservar permisos entre llamadas. ADMINISTRAR exige rol global actual, sin membresía ficticia. Para las otras acciones exigir membresía activa del usuario en la organización indicada, perfil de organización y rol de membresía coincidentes, y estado Verificada.

Un usuario ausente o inactivo devuelve DENEGADO/USUARIO_INACTIVO; organización ausente o membresía inactiva/ajena, DENEGADO/SIN_MEMBRESIA; perfil incompatible, DENEGADO/PERFIL_INCOMPATIBLE; estado no verificado, DENEGADO/ORGANIZACION_NO_VERIFICADA. La decisión incluye instante UTC y, si se leyó una organización, su estado y versión. Un fallo de persistencia declarado mediante NoDisponible se transforma en NO_DISPONIBLE, sin inventar un motivo del enum. Otros errores inesperados se propagan: tampoco conceden permiso.

REGISTRAR_RECOGIDA y CONFIRMAR_RECEPCION devuelven NO_DISPONIBLE hasta el acuerdo T003; no copiar la política del fake. El parámetro referencia pertenece a la titularidad del recurso, que comprueba su contexto. Este incremento no usa esa referencia para sustituir organizacion_id.

## Secuencia y validación

1. Crear pruebas de permiso/denegación, perfil declarado falso, baja de membresía y suspensión entre evaluaciones, rol administrador vigente y fallo de persistencia. Vincular nombres con RF/ESC existentes.
2. Ejecutarlas antes del servicio para comprobar que falta el módulo.
3. Implementar application/autorizacion.py sobre puertos actuales, sin frameworks.
4. Validar suite y arquitectura; mantener composición HTTP desactivada hasta completar proveedor Actor y acuerdos. No afirmar integración DON/RES, carrera evaluación-operación ni NFR medidos.

Análisis de constitución: solo IAM, sin dependencias ni migraciones nuevas, sin cambios a otros contextos/shared. T015 se puede completar con fixtures controlados independientemente de T002; T016 solo parcialmente. T017 sigue pendiente.
