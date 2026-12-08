CREATE TABLE iam.altas_representantes (
    id uuid PRIMARY KEY,
    organizacion_id uuid NOT NULL REFERENCES iam.organizaciones(id),
    usuario_id uuid NOT NULL REFERENCES iam.usuarios(id),
    administrador_id uuid NOT NULL REFERENCES iam.usuarios(id),
    motivo text NOT NULL CHECK (length(trim(motivo)) > 0),
    evidencia_identidad_id uuid NOT NULL REFERENCES iam.evidencias(id),
    evidencia_representacion_id uuid NOT NULL REFERENCES iam.evidencias(id),
    version integer NOT NULL,
    ocurrido_en timestamptz NOT NULL,
    UNIQUE (organizacion_id,usuario_id),
    CHECK (usuario_id <> administrador_id)
);
