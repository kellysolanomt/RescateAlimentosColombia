# Contrato HTTP IAM — propuesta

Prefijo /iam. Cuenta/sesión y expedientes implementados. Contratos previos: openapi.yaml y organizaciones.openapi.yaml; exportación real en docs/architecture/openapi/identity-access.json. El alta de membresías y el primer administrador no están expuestos.

| Método/ruta | Entrada y acceso | Respuesta | Fuente |
|---|---|---|---|
| POST /usuarios | Público: correo, nombre, contraseña; sin rol | 201 id y estado, sin hash | RF-IAM-01 |
| POST /sesiones | Público: correo y contraseña | 201 token y expiraEn; 401 uniforme | RF-IAM-02 |
| DELETE /sesiones/actual | Sesión válida | 204 revocada | RF-IAM-02 |
| POST /organizaciones | Sesión: nombre, identificación, municipio, contacto, perfil | 201 Pendiente; sin membresía automática | RF-IAM-01 |
| GET /organizaciones/{id} | Miembro activo titular o administrador global | 200 expediente; 404 no visible | RF-IAM-03 |
| POST /organizaciones/{id}/evidencias | Actor titular autorizado según política de alta pendiente | 201 evidencia sin aprobación | RF-IAM-04 |
| POST /organizaciones/{id}/decisiones | Administrador ajeno: versionEsperada, aprobar/rechazar, motivo, evidencias | 201 decisión y versión, evento atómico | RF-IAM-04 |
| POST /organizaciones/{id}/reenvios | Miembro titular, expediente Rechazado corregido | 200 Pendiente | RF-IAM-04 |
| POST /organizaciones/{id}/suspensiones | Administrador: versionEsperada y motivo | 201 Suspendida y evento | RF-IAM-05 |

PATCH /organizaciones/{id} corrige nombre, municipio y contacto en Pendiente/Rechazada para miembro activo o administrador; no cambia identificación/perfil ni evidencia histórica. La solicitud inicial no concede representación: incluso su solicitante necesita membresía activa para consultar/corregir el expediente. Membresías y bootstrap siguen pendientes y no se exponen con privilegios implícitos.

Un miembro aporta evidencias Pendiente; solo administrador ajeno puede consignar Aceptada/Rechazada. El servidor fija revisadaPor desde la sesión. No se presumen documentos jurídicos universales ni se certifica evidencia por cargarla.

Propuesta de selección: X-Organizacion-Id validada contra sesión y membresía; debe acordarse al conectar ProveedorActor. No confiar en X-Actor-* en modo real. ADMINISTRAR reconoce rol global. PuertoAutorizacion sigue en proceso, sin inventar endpoint adicional.

Reutilizar shared.api: 422 datos inválidos, 401 autenticación, 403 denegación, 404 no visible, 409 unicidad/estado/versión, 503 indisponibilidad. Sin secretos en detalles.
# Alta administrativa de representantes (incremento 2026-12-07)

POST /iam/organizaciones/{id}/representantes: sesión de administrador global activo ajeno, usuarioId, versionEsperada, motivo y dos evidenciaIds de identidad/representación aceptadas. Respuesta 201 con organización y nueva versión; 401/403/404/409/422/503 con errores comunes. Sin campo rol ni promoción global; no cambia el estado de verificación. Auditoría local y membresía atómicas. Contrato OpenAPI actualizado. Bootstrap solo por comando local, ver bootstrap-quickstart.md. Los apartados previos que indicaban membresías pendientes describen incrementos anteriores; esta propuesta implementada queda pendiente de revisión de Kelly.
