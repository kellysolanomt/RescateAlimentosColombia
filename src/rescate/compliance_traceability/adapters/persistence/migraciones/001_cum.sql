-- CUM: auditoría encadenada y prevalidaciones (specs/004-compliance-traceability/data-model.md).
-- Sin llaves foráneas a otros esquemas (ADR-002): las referencias son texto.

CREATE TABLE IF NOT EXISTS cum.registro_auditoria (
    secuencia bigserial PRIMARY KEY,
    id_evento text NOT NULL UNIQUE,
    referencias text[] NOT NULL,
    participantes text[] NOT NULL,
    contenido jsonb NOT NULL,          -- lo que entra en la huella (I-AUD-3)
    huella_anterior text NOT NULL,
    huella text NOT NULL
);

CREATE INDEX IF NOT EXISTS registro_auditoria_referencias
    ON cum.registro_auditoria USING gin (referencias);

CREATE TABLE IF NOT EXISTS cum.prevalidacion (
    id text PRIMARY KEY,
    lote_id text,
    organizacion_id text NOT NULL,
    creada_en timestamptz NOT NULL,
    datos jsonb NOT NULL
);

CREATE INDEX IF NOT EXISTS prevalidacion_organizacion ON cum.prevalidacion (organizacion_id);
