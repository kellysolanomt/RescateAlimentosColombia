# Aclaraciones de contratos — IAM

Fecha: 2026-12-06. Base: develop ba424fc. Revisión inicial, sin implementación.

Fuentes: [autorizacion.py](../../src/rescate/shared/contratos/autorizacion.py), [fronteras](../../docs/architecture/contratos-frontera.md) y [dominio IAM](../../docs/specs/identity-access/domain.md).

| Contrato actual | Resultado del contraste |
|---|---|
| Actor con usuario, organización y perfil | Construir desde sesión validada; no confiar en cabeceras fake en modo real |
| PUBLICAR y RESERVAR | Coinciden con RF-IAM-03/05: consultar usuario, membresía y estado vigentes |
| ADMINISTRAR | Reconocer rol global sin exigir ni inventar membresía de administrador |
| REGISTRAR_RECOGIDA y CONFIRMAR_RECEPCION | Acordar con RES continuidad bajo suspensión; no aplicar automáticamente el bloqueo de nuevas reservas |
| DENEGADO y sus cuatro motivos | Mantener enums; titularidad del recurso corresponde a DON/RES |
| NO_DISPONIBLE | Fallo técnico nunca concede permiso ni equivale a rechazo documental |
| Versión e instante de evaluación | No garantizan serialización con una suspensión posterior |
| Eventos IAM de verificación, rechazo y suspensión | Ya existen en catálogo; estado y evento se guardan con la misma unidad de trabajo |

## Pendientes

Actualización 2026-12-07: referencias sincronizadas; IAM ya contiene origin/develop ba424fc. Revisados comentarios de conversación, inline y revisiones: no se encontró acuerdo nuevo sobre altas o suspensión. Servicio implementado para tres acciones definidas, sin activar en composición. Análisis previo: [incremento](./authorization-increment.md).

Actualización administrativa: Yeiner autorizó continuar con su propuesta para revisión de Kelly. Comando local de inicialización única y alta de representantes por administrador ajeno, con identidad y representación aceptadas, documentados en administracion-inicial.md. La propuesta implementada no equivale a ratificación del equipo ni suficiencia jurídica de los documentos. El autorregistro sigue sin privilegios. Suspensión para operaciones existentes y carrera evaluación/operación requieren acuerdo DON/RES; foto histórica sigue pendiente con CUM.

## Secuencia de commits propuesta

1. Especificación y aclaraciones.
2. Plan, ADR-006 propuesta, API, modelo de datos y secuencia.
3. Registro y sesiones con pruebas de efectos y errores.
4. Organizaciones, evidencias, decisiones y outbox; membresías según acuerdo.
5. Autorización real y conexión con DON/RES, con integración.
6. Skill spec-to-tests y evidencia; cierre de cobertura y revisión de Kelly.

Cada incremento de código requiere las fases previas de Spec Kit y validaciones de la constitución. No se cambiaron contextos ajenos ni contratos compartidos.
