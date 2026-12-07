# Contrato HTTP — DON, Entrega 2

Rutas `/donaciones`, `/lotes` y `/avisos`. El actor llega por el proveedor de la Fase 0
(`deps.obtener_actor`; en modo *fake*, cabeceras `X-Actor-*`). Sin actor, todas responden **401**
`actor_requerido`. Los errores usan el cuerpo común de `shared/api.py`: `codigo`, `mensaje`,
`requestId` y `detalles`. Las cantidades viajan como Decimal en texto y las fechas-hora en ISO 8601
UTC. El OpenAPI está en `docs/architecture/openapi/donations-inventory.json`.

## POST `/donaciones` — `publicarDonacion` (P1; RF-DON-01, FR-001..003, FR-014)

- **Quién:** cualquier actor; la aplicación exige `autorizar(actor, PUBLICAR).exigir()`. Si IAM
  niega, **403** con el motivo (`perfil_incompatible`, `organizacion_no_verificada`…) y no se crea
  nada (ESC-DON-49). Si IAM no está disponible, **503** `autorizacion_no_disponible`.
- **Cabecera obligatoria:** `Idempotency-Key`, acotada a la organización del actor (research R3).
- **Cuerpo:**
  ```json
  {
    "puntoRecogida": {"direccion": "Cra 10 # 5-20", "municipio": "Funza"},
    "lotes": [
      {
        "alimento": "pan tajado",
        "categoria": "CAT-01",
        "cantidad": "40",
        "unidad": "paquete",
        "pesoUnitarioKg": "0.5",
        "fechaLimite": "2026-12-09",
        "tipoFecha": "duracionMinima",
        "plazoAprovechamiento": "2026-12-08T23:00:00Z",
        "ventanaRecogida": {"inicio": "2026-12-07T13:00:00Z", "fin": "2026-12-07T22:00:00Z"},
        "conservacion": "lugar fresco y seco",
        "declaracionAptitud": true
      }
    ]
  }
  ```
- **201** (primera vez) o **200** (reintento con la misma clave y el mismo cuerpo):
  ```json
  {
    "donacionId": "…",
    "publicadaEn": "2026-12-06T20:00:00Z",
    "lotes": [
      {"loteId": "…", "estado": "Publicado", "motivos": [], "alertaVencimiento": true},
      {"loteId": "…", "estado": "Borrador", "motivos": ["fecha_limite_vencida"], "alertaVencimiento": false}
    ]
  }
  ```
  `publicadaEn` es nulo si todos los lotes quedaron en `Borrador`. Un lote en `Borrador` **no** es
  un error HTTP: la donación se crea igual (ESC-DON-48).
- **Motivos por lote:**
  - `fecha_limite_vencida` (I-LOT-1);
  - `categoria_no_admitida` (I-LOT-2);
  - `plazo_posterior_a_fecha_limite` y `plazo_vencido` (I-LOT-3);
  - `ventana_invalida` (I-LOT-4);
  - `unidad_no_admitida`;
  - `cantidad_invalida`;
  - `declaracion_requerida` (I-LOT-11).
- **409** `clave_idempotencia_reutilizada`: la misma clave con otro cuerpo.
- **422** (toda la donación): cuerpo fuera de esquema, `lotes` vacío (I-DON-1), municipio fuera del
  piloto, fechas mal formadas.
- No llama a CUM (FR-003, ESC-DON-07).

## GET `/lotes/propios` — `consultarLotesPropios` (P1; RF-DON-10, FR-019)

- **Quién:** perfil `DONANTE`. Cualquier otro perfil recibe **403** `perfil_incompatible`.
- **Consulta:** `pagina` (≥ 1, por defecto 1) y `tamanoPagina` (1..50, por defecto 20).
- **200:**
  ```json
  {
    "pagina": 1, "tamanoPagina": 20, "total": 2,
    "lotes": [
      {"loteId": "…", "donacionId": "…", "alimento": "arroz", "categoria": "CAT-02",
       "estado": "Publicado", "motivos": [], "unidad": "kg",
       "cantidadTotal": "40", "disponible": "10", "comprometida": "30", "entregada": "0",
       "faltante": "0", "noAprovechada": "0",
       "fechaLimite": "2026-12-20", "tipoFecha": "duracionMinima",
       "plazoAprovechamiento": "…", "vigente": true}
    ]
  }
  ```
  Incluye todos los estados, ordenados por `creadoEn` descendente. Solo lotes con
  `donanteId = actor.organizacion_id` (ESC-DON-47). `entregada` es el contador `consumida`.
  `vigente` se calcula con la hora del momento.

## GET `/lotes` — `consultarCatalogo` (P2; RF-DON-05, FR-004, FR-005)

- **Quién:** cualquier actor autenticado (receptora, donante o administrador; ESC-DON-51).
- **Consulta:** todos los parámetros son opcionales.
  - `municipio`: `Funza`, `Mosquera` o `Madrid`.
  - `categoria`: `CAT-NN`.
  - `disponibleMinimo`: Decimal > 0 en texto, comparado en la unidad de cada lote (ESC-DON-46).
  - `pagina` y `tamanoPagina`.
- **200:** lotes **elegibles** por la hora con `disponible > 0` y `≥ disponibleMinimo`, ordenados
  por `limiteUtc` y luego por `loteId`:
  ```json
  {
    "pagina": 1, "tamanoPagina": 20, "total": 1,
    "lotes": [
      {"loteId": "…", "alimento": "pan tajado", "categoria": "CAT-01", "municipio": "Funza",
       "direccion": "Cra 10 # 5-20", "disponible": "25", "unidad": "paquete",
       "pesoUnitarioKg": "0.5", "fechaLimite": "2026-12-09", "tipoFecha": "duracionMinima",
       "plazoAprovechamiento": "…", "ventanaRecogida": {"inicio": "…", "fin": "…"},
       "conservacion": "lugar fresco y seco", "donanteId": "…"}
    ]
  }
  ```
  No incluye los `Borrador` ni los lotes con el plazo o la fecha límite cumplidos, aunque su estado
  guardado siga `Publicado` (ESC-DON-22, ESC-DON-50).
- **422:** parámetro inválido (municipio fuera del piloto, `disponibleMinimo` ≤ 0, `tamanoPagina`
  > 50).

## GET `/avisos` — `consultarAvisos` (P2; RF-DON-06, FR-015)

- **Quién:**
  - perfil `DONANTE`: solo los avisos de su organización;
  - perfil `ADMINISTRADOR` con `autorizar(actor, ADMINISTRAR)` permitido: todos;
  - cualquier otro: **403** `perfil_incompatible`.
- **Consulta:** `pagina` y `tamanoPagina`.
- **200:**
  ```json
  {
    "pagina": 1, "tamanoPagina": 20, "total": 1,
    "avisos": [
      {"avisoId": "…", "tipo": "alertaVencimiento", "loteId": "…", "donanteId": "…",
       "fechaLimite": "2026-12-09", "tipoFecha": "vencimiento", "disponible": "20",
       "creadoEn": "2026-12-06T20:00:00Z"}
    ]
  }
  ```
  Orden: `creadoEn` descendente.

## Sin ruta HTTP

- `GestionInventario` (`comprometer`, `liberar`, `consumir`) y `CatalogoCategorias`: puertos en
  proceso, ver [puertos.md](puertos.md).
- La revisión horaria (P3) no se expone por HTTP (research R5).
