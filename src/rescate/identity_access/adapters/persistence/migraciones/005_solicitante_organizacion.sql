ALTER TABLE iam.organizaciones ADD COLUMN solicitante_id uuid REFERENCES iam.usuarios(id);
UPDATE iam.organizaciones AS o
SET solicitante_id = m.usuario_id
FROM iam.movimientos_organizacion AS m
WHERE m.organizacion_id = o.id AND m.tipo = 'SolicitudCreada' AND m.version = 1;
