-- Bandeja de salida (outbox) común: cada contexto inserta sus eventos en la misma
-- transacción que su cambio; el publicador los entrega al menos una vez (ADR-003).
CREATE TABLE IF NOT EXISTS shared.outbox (
    id_evento       uuid PRIMARY KEY,
    tipo            text        NOT NULL,
    contexto        text        NOT NULL,
    version_esquema integer     NOT NULL,
    agregado_id     text        NOT NULL,
    ocurrido_en     timestamptz NOT NULL,
    request_id      text,
    carga           jsonb       NOT NULL,
    registrado_en   timestamptz NOT NULL DEFAULT now(),
    publicado_en    timestamptz,
    intentos        integer     NOT NULL DEFAULT 0,
    ultimo_error    text
);

CREATE INDEX IF NOT EXISTS outbox_pendientes
    ON shared.outbox (registrado_en, id_evento)
    WHERE publicado_en IS NULL;
