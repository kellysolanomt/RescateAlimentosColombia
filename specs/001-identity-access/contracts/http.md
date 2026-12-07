# Contrato HTTP IAM — propuesta

Prefijo /iam. Registro/inicio/cierre implementados y su OpenAPI inicial validado; el resto de la tabla sigue siendo diseño pendiente de ampliar en OpenAPI antes de integrar.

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

Faltan los contratos de modificación del expediente, membresías y bootstrap; no declarar ESC-IAM-28 cubierto solo por reenvío. No exponer estos caminos con privilegios implícitos.

Propuesta de selección: X-Organizacion-Id validada contra sesión y membresía; debe acordarse al conectar ProveedorActor. No confiar en X-Actor-* en modo real. ADMINISTRAR reconoce rol global. PuertoAutorizacion sigue en proceso, sin inventar endpoint adicional.

Reutilizar shared.api: 422 datos inválidos, 401 autenticación, 403 denegación, 404 no visible, 409 unicidad/estado/versión, 503 indisponibilidad. Sin secretos en detalles.
