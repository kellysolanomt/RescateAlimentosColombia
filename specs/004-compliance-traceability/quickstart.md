# Quickstart — validar CUM de punta a punta

Guía para comprobar la spec 004. Los contratos están en `contracts/`, las entidades en `data-model.md`.

## Requisitos

- `uv` y Docker con Compose (como en el README del repositorio).
- Opcional: `GEMINI_API_KEY` en `.env`, solo para probar el modo `IA` real. Sin ella, la prevalidación funciona en modo `Reglas`.

## 1. Pruebas automáticas

```bash
uv run pytest -q tests/compliance_traceability              # dominio, aplicación, HTTP (memoria)
docker compose up -d db
DATABASE_URL=postgresql+psycopg://rescate:rescate@localhost:5432/rescate \
  uv run pytest -q -m integracion tests/compliance_traceability
uv run ruff check src tests
```

Resultado esperado: todas pasan. Las pruebas citan su `ESC-CUM-NN` (01, 02, 03, 04, 08, 09, 10, 11, 12, 16, 30).

## 2. Flujo manual con la app (modo *fake*)

```bash
uv run uvicorn rescate.main:create_app --factory --reload
```

1. **Generar eventos:** crear una reserva sobre `lote-demo-1` con `POST /reservas`, como receptora `X-Actor-Perfil: RECEPTORA`, y una `Idempotency-Key`. El publicador del *outbox* (cada 2 s) entrega `ReservaCreada` e `InventarioComprometido` a CUM.
2. **Expediente como administrador:** `GET /auditoria/expedientes/lote-demo-1` con `X-Actor-Perfil: ADMINISTRADOR`. Se esperan los registros en orden y `integridad.integra = true`.
3. **Acceso negado:** la misma consulta con otra receptora. Se espera 403 `no_participante`, y el administrador ve el registro `ConsultaHistorialDenegada` en el expediente del identificador.
4. **Prevalidación sin IA:** `POST /prevalidaciones` como donante, con la fecha límite de ayer. Se espera 201, `modo: "Reglas"`, `estado: "Completada"` y el hallazgo `R-PRE-1`.
5. **Prevalidación con imagen y sin clave:** el mismo cuerpo con `imagen`. Se espera 201, `estado: "Degradada"` y `motivoDegradacion: "IADeshabilitada"`.
6. **Con clave:** con `GEMINI_API_KEY`, una foto de etiqueta cuya fecha difiera de la declarada. Se espera `modo: "IA"` y el hallazgo `IA-FECHA`.

## 3. Integridad ante alteración (con PostgreSQL)

Con registros asentados, alterar uno directamente en la base:

```sql
UPDATE cum.registro_auditoria SET contenido = jsonb_set(contenido, '{datos,cantidadReservada}', '"999"') WHERE secuencia = 2;
```

`GET /auditoria/expedientes/<id>` debe responder `integra: false` y `primerRegistroRoto: 2` (ESC-CUM-04).

## Resultado de la validación (2026-12-06)

Ejecutada con el servidor real (`uvicorn`) y PostgreSQL 16 en Docker:

| Paso | Resultado |
|---|---|
| 1. Pruebas | 127 pasan con PostgreSQL (63 de CUM, 6 de integración); Ruff limpio |
| 2.1 Reserva | 201; el *outbox* entregó `InventarioComprometido` y `ReservaCreada` a CUM |
| 2.2 Expediente (admin) | 200, 2 registros, `integra: true` |
| 2.3 Organización ajena | 403 `no_participante`, con `requestId`; queda `ConsultaHistorialDenegada` en la cadena |
| 2.4 Prevalidación vencida | 201, `Reglas`, `Completada`, hallazgo `R-PRE-1` |
| 2.5 Imagen sin clave | 201, `Reglas`, `Degradada`, `IADeshabilitada` |
| 2.6 Con clave de Gemini | **No ejecutado:** el equipo aún no tiene `GEMINI_API_KEY`. El adaptador está probado con un cliente simulado |
| 3. Alteración en la base | `integra: false`, `primerRegistroRoto: 2`, y log `cadena_auditoria_rota` |
