CREATE TABLE iam.usuarios (
    id uuid PRIMARY KEY,
    correo_normalizado text NOT NULL,
    nombre text NOT NULL CHECK (length(trim(nombre)) > 0),
    hash_credencial text NOT NULL,
    estado text NOT NULL DEFAULT 'Activo' CHECK (estado IN ('Activo', 'Deshabilitado')),
    administrador_global boolean NOT NULL DEFAULT false,
    CONSTRAINT iam_usuarios_correo_uq UNIQUE (correo_normalizado),
    CHECK (correo_normalizado = lower(trim(correo_normalizado)))
);

CREATE TABLE iam.sesiones (
    id uuid PRIMARY KEY,
    usuario_id uuid NOT NULL REFERENCES iam.usuarios(id),
    creada_en timestamptz NOT NULL,
    expira_en timestamptz NOT NULL,
    revocada_en timestamptz,
    CHECK (expira_en = creada_en + interval '30 minutes')
);
CREATE INDEX iam_sesiones_usuario_idx ON iam.sesiones (usuario_id);
