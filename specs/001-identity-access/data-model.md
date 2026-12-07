# Modelo de datos IAM propuesto

Esquema iam; UUID e instantes UTC. Modelo previo a migraciones, sin SQL aplicado.

| Tabla | Campos | Restricciones |
|---|---|---|
| usuarios | id, correo_normalizado, nombre, hash_credencial, estado, administrador_global | Correo UNIQUE; rol global no asignable por autorregistro |
| sesiones | id, usuario_id, creada_en, expira_en, revocada_en | FK local; sin token legible persistido |
| organizaciones | id, identificacion_tipo/valor, nombre, municipio, contacto, perfil, estado, version | UNIQUE(tipo, valor); tipos admitidos pendientes |
| membresias | id, usuario_id, organizacion_id, rol, estado | FK locales; UNIQUE(usuario, organizacion); procedimiento de alta pendiente |
| evidencias | id, organizacion_id, criterio, referencia, tipo, emisor, fecha_emision, vigencia, resultado, usuario_representado_id | Vigencia nullable; no inventar documentos jurídicos |
| decisiones | id, organizacion_id, administrador_id, estados, motivo, instante, version_organizacion | Motivo no vacío; decisión/estado/evento atómicos |
| decisiones_evidencias | decision_id, evidencia_id | FK locales; conserva las evidencias de cada decisión |

Sin joins ni FK hacia contextos ajenos. Una evidencia utilizada en una decisión no se sobrescribe: correcciones generan otra evidencia. No se expone hash de credenciales ni documentación a otros actores.

Pendiente → Verificada/Rechazada; Rechazada → Pendiente por reenvío; Verificada → Suspendida. No inventar reactivación. Bloqueo/versionado evita decisiones sobre una versión antigua: conflicto 409 sin evento duplicado. Un fallo de outbox revierte estado y decisión. El reenvío conserva historial local sin inventar evento compartido.
