CREATE TABLE iam.administracion_inicial (
    unica boolean PRIMARY KEY DEFAULT true CHECK (unica),
    usuario_id uuid NOT NULL REFERENCES iam.usuarios(id),
    ocurrido_en timestamptz NOT NULL
);
