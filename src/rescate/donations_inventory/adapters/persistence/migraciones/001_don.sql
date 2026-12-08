-- DON, Entrega 2: donaciones, lotes, asignaciones, avisos e idempotencia de la publicación.
-- Fuente: specs/002-donations-inventory/data-model.md («Tablas»). Sin llaves foráneas fuera
-- de `don` (ADR-002): donante_id y reserva_id son texto.

CREATE TABLE don.donacion (
    id            text PRIMARY KEY,
    donante_id    text NOT NULL,
    direccion     text NOT NULL,
    municipio     text NOT NULL CHECK (municipio IN ('Funza', 'Mosquera', 'Madrid')),
    lotes         text[] NOT NULL CHECK (cardinality(lotes) >= 1),
    creada_en     timestamptz NOT NULL,
    publicada_en  timestamptz
);

CREATE TABLE don.lote (
    id                    text PRIMARY KEY,
    donacion_id           text NOT NULL REFERENCES don.donacion (id),
    donante_id            text NOT NULL,
    municipio             text NOT NULL,
    alimento              text NOT NULL CHECK (alimento <> ''),
    categoria             text NOT NULL,
    cantidad_total        numeric NOT NULL,
    unidad                text NOT NULL,
    peso_unitario_kg      numeric NOT NULL,
    fecha_limite          date NOT NULL,
    tipo_fecha            text NOT NULL
        CHECK (tipo_fecha IN ('vencimiento', 'duracionMinima', 'estimada')),
    limite_utc            timestamptz NOT NULL,
    plazo_aprovechamiento timestamptz NOT NULL,
    ventana_inicio        timestamptz NOT NULL,
    ventana_fin           timestamptz NOT NULL,
    conservacion          text NOT NULL,
    declaracion_por       text,
    declaracion_en        timestamptz,
    comprometida          numeric NOT NULL DEFAULT 0 CHECK (comprometida >= 0),
    consumida             numeric NOT NULL DEFAULT 0 CHECK (consumida >= 0),
    no_aprovechada        numeric NOT NULL DEFAULT 0 CHECK (no_aprovechada >= 0),
    faltante              numeric NOT NULL DEFAULT 0 CHECK (faltante >= 0),
    -- I-LOT-5 en la base: ningún UPDATE puede dejar el disponible negativo.
    disponible            numeric GENERATED ALWAYS AS
        (cantidad_total - comprometida - consumida - no_aprovechada - faltante) STORED,
    estado                text NOT NULL CHECK (estado IN ('Borrador', 'Publicado', 'Agotado')),
    motivos               text[] NOT NULL DEFAULT '{}',
    alertado              boolean NOT NULL DEFAULT false,
    recordado             boolean NOT NULL DEFAULT false,
    creado_en             timestamptz NOT NULL,
    publicado_en          timestamptz,
    -- Un Borrador puede guardar una cantidad inválida con su motivo, pero nunca mueve
    -- inventario; por eso el CHECK de I-LOT-5 se exige a los lotes publicados.
    CONSTRAINT lote_disponible_no_negativo CHECK (estado = 'Borrador' OR disponible >= 0),
    CONSTRAINT lote_borrador_sin_movimientos CHECK (
        estado <> 'Borrador'
        OR (comprometida = 0 AND consumida = 0 AND no_aprovechada = 0 AND faltante = 0)
    ),
    CONSTRAINT lote_publicado_valido CHECK (
        estado = 'Borrador'
        OR (unidad IN ('unidad', 'kg', 'litro', 'paquete')
            AND cantidad_total > 0 AND peso_unitario_kg > 0
            AND declaracion_por IS NOT NULL AND publicado_en IS NOT NULL)
    )
);

-- Catálogo (P2): lotes publicados por municipio y categoría, en orden de fecha límite.
CREATE INDEX lote_catalogo ON don.lote (municipio, categoria, limite_utc, id)
    WHERE estado = 'Publicado';
-- «Mis lotes».
CREATE INDEX lote_por_donante ON don.lote (donante_id, creado_en);
-- Revisión horaria (P3): solo los lotes que aún pueden recibir un aviso.
CREATE INDEX lote_revision ON don.lote (limite_utc)
    WHERE estado = 'Publicado' AND tipo_fecha <> 'estimada' AND NOT (alertado AND recordado);

CREATE TABLE don.asignacion (
    id                    text PRIMARY KEY,
    lote_id               text NOT NULL REFERENCES don.lote (id),
    reserva_id            text NOT NULL,
    clave_idempotencia    text NOT NULL,
    cantidad              numeric NOT NULL CHECK (cantidad > 0),
    cantidad_entregada    numeric,
    cantidad_faltante     numeric,
    volvio_al_disponible  boolean,
    estado                text NOT NULL
        CHECK (estado IN ('Comprometida', 'Liberada', 'Consumida')),
    creada_en             timestamptz NOT NULL,
    cerrada_en            timestamptz,
    -- I-LOT-7: la clave es única por reserva (PL-DON-20).
    CONSTRAINT asignacion_clave_por_reserva UNIQUE (reserva_id, clave_idempotencia)
);

CREATE INDEX asignacion_por_lote ON don.asignacion (lote_id);

CREATE TABLE don.aviso (
    id           text PRIMARY KEY,
    lote_id      text NOT NULL REFERENCES don.lote (id),
    donante_id   text NOT NULL,
    tipo         text NOT NULL CHECK (tipo IN ('alertaVencimiento', 'recordatorioFinal')),
    fecha_limite date NOT NULL,
    tipo_fecha   text NOT NULL,
    disponible   numeric NOT NULL,
    creado_en    timestamptz NOT NULL,
    -- FR-017: como máximo un aviso por lote y tipo.
    CONSTRAINT aviso_uno_por_lote_y_tipo UNIQUE (lote_id, tipo)
);

CREATE INDEX aviso_por_donante ON don.aviso (donante_id, creado_en DESC);

CREATE TABLE don.solicitud_publicacion (
    organizacion_id text NOT NULL,
    clave           text NOT NULL,
    huella          text NOT NULL,
    donacion_id     text NOT NULL REFERENCES don.donacion (id),
    creada_en       timestamptz NOT NULL,
    PRIMARY KEY (organizacion_id, clave)
);
