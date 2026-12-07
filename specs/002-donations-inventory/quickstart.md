# Quickstart — validar DON de punta a punta

Guía para comprobar la spec 002 cuando esté implementada. Los contratos están en
[contracts/](contracts/) y las entidades, en [data-model.md](data-model.md). Los ejemplos de
cuerpo están en [contracts/api.md](contracts/api.md) y no se repiten aquí.

## Requisitos

- `uv` y Docker con Compose (como en el README del repositorio).
- Modo *fake* de autenticación (`AUTENTICACION=fake`, por defecto): el actor va en las cabeceras
  `X-Actor-Usuario`, `X-Actor-Organizacion` y `X-Actor-Perfil`.

## 1. Pruebas automáticas

```bash
uv run pytest -q tests/donations_inventory                    # dominio, aplicación, HTTP (memoria)
uv run pytest -q tests/reservations_logistics                 # SC-005: RES contra el adaptador real
docker compose up -d db
DATABASE_URL=postgresql+psycopg://rescate:rescate@localhost:5432/rescate \
  uv run pytest -q -m integracion tests/donations_inventory   # concurrencia, I-LOT-5, reversión
uv run ruff check src tests && uv run ruff format --check src tests
python skills/hexagonal-guard/scripts/hexagonal_guard.py
```

**Resultado esperado:**
- todas las pruebas pasan y `hexagonal-guard` reporta 0 violaciones;
- `test_trazabilidad.py` confirma que cada ESC-DON del alcance de E2 (research R6) tiene su prueba
  con la misma etiqueta `@RF-DON`.

## 2. Flujo manual con la app (P1 y P2)

```bash
uv run uvicorn rescate.main:create_app --factory --reload
```

1. **Publicar (ESC-DON-01, 48):**
   - Petición: `POST /donaciones` como `DONANTE` de `org-espiga`, con `Idempotency-Key: pub-1` y
     tres lotes, uno de ellos con la fecha límite de ayer.
   - Se espera 201, dos lotes `Publicado`, uno `Borrador` con `fecha_limite_vencida` y dos
     `LotePublicado` en el *outbox*.
2. **Reintento (decisión de PL-DON-19):** se repite el paso 1 con la misma clave y el mismo cuerpo.
   Se espera 200 con el mismo `donacionId`; con otro cuerpo, 409 `clave_idempotencia_reutilizada`.
3. **Mis lotes (ESC-DON-47):** `GET /lotes/propios` como el mismo donante devuelve los tres lotes,
   el `Borrador` con su motivo. Como otra organización donante, no ve ninguno.
4. **Catálogo (ESC-DON-21, 46, 51):**
   - `GET /lotes?municipio=Funza&disponibleMinimo=10` como `RECEPTORA` muestra solo los lotes
     elegibles, ordenados por fecha límite.
   - Sin cabeceras de actor, se espera 401.
5. **Reserva contra el inventario real (SC-005, ESC-DON-08):**
   - `POST /reservas` como `RECEPTORA` sobre un lote publicado en el paso 1 devuelve 201.
   - `GET /lotes/propios` del donante muestra el disponible reducido y lo comprometido.
   - Una reserva por más del disponible responde 409 `inventario_insuficiente`.
6. **Alerta al publicar (ESC-DON-23, parte de plataforma):**
   - Publicar un lote `CAT-06` de tipo `vencimiento` con la fecha límite dentro de 3 días.
   - `GET /avisos` como el donante y como `ADMINISTRADOR` muestra 1 `alertaVencimiento`.
   - Con un lote de tipo `estimada` no aparece ninguna.

## 3. Con PostgreSQL

Con `docker compose up`, repetir el paso 2. Además:

- **Concurrencia (ESC-DON-09):** lo cubre la prueba de integración con dos hilos y conexiones
  reales (30 y 20 sobre 40). Resultado esperado: una asignación, un 409 y `disponible = 10`.
- **I-LOT-5 en la base:** un
  `UPDATE don.lote SET comprometida = cantidad_total + 1 WHERE id = '…'` manual debe fallar por el
  `CHECK (disponible >= 0)`.
- **Caída de la base (ESC-DON-38):** `docker compose stop db` durante una reserva da 503 rápido; al
  volver la base, el reintento con la misma clave devuelve la asignación original.

## 4. Revisión horaria (P3, solo si se implementó)

```bash
uv run python -m rescate.donations_inventory.revision_alertas
```

- Ejecutarla dos veces seguidas no duplica avisos (ESC-DON-24).
- Las pruebas con hora controlada cubren ESC-DON-25, 26 y 40.

## Resultado de la validación

Pendiente: se completa al terminar `/speckit-implement`, con el entorno de ejecución. Los NFR
(ESC-DON-36, 37 y 39) no se miden en este quickstart y no se reportan sin medición.
