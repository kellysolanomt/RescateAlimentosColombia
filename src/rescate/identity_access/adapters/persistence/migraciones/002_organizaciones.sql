CREATE TABLE iam.organizaciones (
    id uuid PRIMARY KEY,
    nombre text NOT NULL CHECK (length(trim(nombre)) > 0),
    perfil text NOT NULL CHECK (perfil IN ('DONANTE', 'RECEPTORA')),
    identificacion_tipo text NOT NULL CHECK (length(trim(identificacion_tipo)) > 0),
    identificacion_valor text NOT NULL CHECK (length(trim(identificacion_valor)) > 0),
    municipio text NOT NULL CHECK (length(trim(municipio)) > 0),
    contacto text NOT NULL CHECK (length(trim(contacto)) > 0),
    estado text NOT NULL CHECK (estado IN ('Pendiente','Verificada','Rechazada','Suspendida')),
    version integer NOT NULL CHECK (version > 0),
    CONSTRAINT iam_organizaciones_identificacion_uq UNIQUE (identificacion_tipo, identificacion_valor)
);
CREATE TABLE iam.membresias (
    usuario_id uuid NOT NULL REFERENCES iam.usuarios(id),
    organizacion_id uuid NOT NULL REFERENCES iam.organizaciones(id),
    rol text NOT NULL CHECK (rol IN ('DONANTE','RECEPTORA')),
    activa boolean NOT NULL,
    PRIMARY KEY (usuario_id, organizacion_id)
);
CREATE TABLE iam.evidencias (
    id uuid PRIMARY KEY,
    organizacion_id uuid NOT NULL REFERENCES iam.organizaciones(id),
    criterio text NOT NULL CHECK (criterio IN ('ESAL','OBJETO_SOCIAL','LOGISTICA','IDENTIDAD','REPRESENTACION')),
    referencia text NOT NULL,
    tipo text NOT NULL,
    emisor text NOT NULL,
    fecha_emision date NOT NULL,
    vigencia date,
    resultado text NOT NULL CHECK (resultado IN ('Pendiente','Aceptada','Rechazada')),
    usuario_representado_id uuid REFERENCES iam.usuarios(id),
    revisada_por uuid REFERENCES iam.usuarios(id),
    CHECK ((resultado = 'Pendiente' AND revisada_por IS NULL)
        OR (resultado <> 'Pendiente' AND revisada_por IS NOT NULL))
);
CREATE TABLE iam.decisiones (
    id uuid PRIMARY KEY,
    organizacion_id uuid NOT NULL REFERENCES iam.organizaciones(id),
    administrador_id uuid NOT NULL REFERENCES iam.usuarios(id),
    motivo text NOT NULL CHECK (length(trim(motivo)) > 0),
    ocurrida_en timestamptz NOT NULL,
    estado_anterior text NOT NULL,
    estado_nuevo text NOT NULL,
    version_organizacion integer NOT NULL,
    tipo_evento text NOT NULL CHECK (tipo_evento IN ('OrganizacionVerificada','OrganizacionRechazada','OrganizacionSuspendida')),
    UNIQUE (organizacion_id, version_organizacion)
);
CREATE TABLE iam.decisiones_evidencias (
    decision_id uuid NOT NULL REFERENCES iam.decisiones(id),
    evidencia_id uuid NOT NULL REFERENCES iam.evidencias(id),
    PRIMARY KEY (decision_id, evidencia_id)
);
CREATE TABLE iam.movimientos_organizacion (
    id uuid PRIMARY KEY,
    organizacion_id uuid NOT NULL REFERENCES iam.organizaciones(id),
    usuario_id uuid NOT NULL REFERENCES iam.usuarios(id),
    tipo text NOT NULL,
    estado_anterior text,
    estado_nuevo text NOT NULL,
    version integer NOT NULL,
    ocurrido_en timestamptz NOT NULL,
    UNIQUE (organizacion_id, version)
);
