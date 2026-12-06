CREATE TABLE IF NOT EXISTS res.reserva (
    id text PRIMARY KEY,
    estado text NOT NULL,
    vence_en timestamptz NOT NULL,
    datos jsonb NOT NULL
);

CREATE INDEX IF NOT EXISTS res_reserva_vencimiento
    ON res.reserva (vence_en, id) WHERE estado = 'activa';

CREATE TABLE IF NOT EXISTS res.reintento (
    alcance text PRIMARY KEY,
    solicitud text NOT NULL,
    resultado jsonb NOT NULL
);
