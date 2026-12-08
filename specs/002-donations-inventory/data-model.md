# Data Model — DON, Entrega 2

Fuente del dominio: `docs/specs/donations-inventory/domain.md` §3 (agregados, invariantes `I-LOT`,
`I-DON` y transiciones T1–T12). Aquí solo se indica cómo se materializa en E2. Las decisiones están
en [research.md](research.md); el diagrama, en `docs/architecture/modelo-datos-don.mmd`.

## Lote (agregado raíz transaccional)

| Campo | Tipo | Regla |
|---|---|---|
| `id` | texto (UUID) | Asignado por DON |
| `donacionId` | texto | Donación a la que pertenece |
| `donanteId` | texto | Organización donante (IAM); copiado de la donación para filtrar «mis lotes» |
| `municipio` | `Funza` · `Mosquera` · `Madrid` | Copiado del punto de recogida para el filtro del catálogo |
| `alimento` | texto no vacío | P. ej. «pan blanco tajado» |
| `categoria` | `CAT-01`..`CAT-06` | I-LOT-2 |
| `cantidadTotal` | Decimal > 0 | Con `unidad` |
| `unidad` | `unidad` · `kg` · `litro` · `paquete` | §3.1 |
| `pesoUnitarioKg` | Decimal > 0 | Lo usa CUM para los kg rescatados |
| `fechaLimite` | fecha | Con `tipoFecha`; I-LOT-1 |
| `tipoFecha` | `vencimiento` · `duracionMinima` · `estimada` | I-LOT-10 |
| `limiteUtc` | fecha-hora UTC | Fin del día de `fechaLimite` en Colombia, en UTC (research R4). Derivado al crear |
| `plazoAprovechamiento` | fecha-hora UTC | I-LOT-3: posterior a la hora de publicación y `≤ limiteUtc` |
| `ventanaRecogida` | `{inicio, fin}` UTC | I-LOT-4: `inicio < fin ≤ plazoAprovechamiento`; no se recorta |
| `conservacion` | texto | Declarado por el donante |
| `declaracion` | `{aceptadaPor, aceptadaEn}` | I-LOT-11; nulo si no se aceptó (el lote queda en `Borrador`) |
| `comprometida`, `consumida`, `noAprovechada`, `faltante` | Decimal ≥ 0 | Contadores de I-LOT-5. `noAprovechada` y `faltante` solo crecen |
| `disponible` | Decimal ≥ 0 | **Derivado:** `cantidadTotal − comprometida − consumida − noAprovechada − faltante` (I-LOT-5) |
| `estado` | `Borrador` · `Publicado` · `Agotado` | E2 no usa `Cerrado`, `Vencido` ni `Retirado` (Supuestos de la spec); la vigencia los cubre por la hora |
| `motivos` | lista de códigos | Solo si `Borrador` (research R3) |
| `alertado`, `recordado` | booleano | Evitan repetir avisos (§5.1) |
| `creadoEn`, `publicadoEn` | fecha-hora UTC | `publicadoEn` nulo si `Borrador` |

### Vigencia y elegibilidad (calculadas, no guardadas)

- `vigente(ahora)` = `estado ∈ {Publicado, Agotado}` ∧ `ahora < plazoAprovechamiento` ∧
  `ahora < limiteUtc`.
- `elegible(ahora)` = `vigente(ahora)` ∧ `estado = Publicado`.

### Transiciones en E2

| # | Antes | Comando | Condición | Después | Efecto en contadores |
|---|---|---|---|---|---|
| T1 | (nuevo) | publicar | Pasa todas las invariantes | `Publicado` (+ alerta si aplica) | — |
| T1′ | (nuevo) | publicar | Falla alguna invariante | `Borrador` con `motivos` | — |
| T3 | `Publicado` | comprometer | Elegible; `cantidad ≤ disponible`; queda > 0 | `Publicado` | `comprometida += c` |
| T2 | `Publicado` | comprometer | Ídem; queda 0 | `Agotado` | `comprometida += c` |
| T4 | `Publicado` / `Agotado` | liberar | Vigente | `Publicado` | `comprometida −= c` |
| T8/T12 (por la hora) | `Publicado` / `Agotado` | liberar | No vigente | sin cambio | `comprometida −= c`; `noAprovechada += c` |
| — | `Publicado` / `Agotado` | consumir | Vigente; `0 < e ≤ c` | sin cambio | `comprometida −= c`; `consumida += e`; `faltante += c − e` |

Al consumir o al liberar sin volver al disponible, el disponible no cambia. Al liberar un lote
vigente, crece en `c`.

## Asignacion (entidad dentro del lote)

| Campo | Tipo | Regla |
|---|---|---|
| `id` | texto (UUID) | Referencia estable que DON devuelve a RES |
| `loteId` | texto | Lote dueño |
| `reservaId` | texto | Reserva de RES; sin FK |
| `claveIdempotencia` | texto | **Única por reserva**: `(reservaId, claveIdempotencia)` (I-LOT-7, research R2) |
| `cantidad` | Decimal > 0 | En la unidad del lote |
| `cantidadEntregada` | Decimal o nulo | Solo si `Consumida` |
| `cantidadFaltante` | Decimal o nulo | `cantidad − cantidadEntregada`, solo si `Consumida` |
| `volvioAlDisponible` | booleano o nulo | Solo si `Liberada` |
| `estado` | `Comprometida` · `Liberada` · `Consumida` | `Liberada` y `Consumida` son finales |
| `creadaEn`, `cerradaEn` | fecha-hora UTC | |

**Idempotencia de `comprometer`:**
- Si la clave existe para la misma reserva, con el mismo lote y la misma cantidad, se devuelve la
  asignación original sin evento (ESC-DON-12).
- Si existe para la misma reserva con otro lote u otra cantidad, se rechaza con
  `clave_idempotencia_reutilizada` (ESC-DON-13).
- La misma clave con otra reserva es una asignación distinta (ESC-DON-54).
- Liberar o consumir una asignación que ya no está `Comprometida` da `asignacion_no_comprometida`.

## Donacion (agregado)

| Campo | Tipo | Regla |
|---|---|---|
| `id` | texto (UUID) | |
| `donanteId` | texto | `actor.organizacion_id`; IAM autoriza `PUBLICAR` (I-DON-2) |
| `puntoRecogida` | `{direccion, municipio}` | Municipio del piloto |
| `lotes` | lista de ids | Al menos uno (I-DON-1) |
| `publicadaEn` | fecha-hora UTC o nulo | Nulo si todos los lotes quedaron en `Borrador` |

## SolicitudPublicacion (idempotencia de `POST /donaciones`)

`{organizacionId, clave, huella, donacionId, creadaEn}`.
- La `huella` es el SHA-256 del cuerpo canónico (JSON con claves ordenadas, Decimal en texto).
- Misma clave y misma huella: 200 con la donación original, leída en su estado actual.
- Otra huella: 409 `clave_idempotencia_reutilizada`.

## Aviso (bandeja de la plataforma)

| Campo | Tipo | Regla |
|---|---|---|
| `id` | texto (UUID) | |
| `loteId`, `donanteId` | texto | El donante ve los de su organización; el administrador, todos |
| `tipo` | `alertaVencimiento` · `recordatorioFinal` | Igual a `tipoAlerta` del evento |
| `fechaLimite`, `tipoFecha` | | Copiados del lote para mostrar sin otra consulta |
| `disponible` | Decimal | Al momento del aviso |
| `creadoEn` | fecha-hora UTC | |

Como máximo un aviso por `(loteId, tipo)` (FR-017).

**Reglas de generación:**
- **Al publicar** (`alertaVencimiento`): tipo `vencimiento` o `duracionMinima`, `disponible > 0` y
  `limiteUtc − ahora < 5 días`.
- **En la revisión horaria:**
  - lo mismo para los lotes con `NOT alertado`;
  - el `recordatorioFinal` para los lotes con `NOT recordado` y `limiteUtc − ahora < 24 h`;
  - en los dos casos, solo lotes elegibles con `disponible > 0` (FR-018).

## Categoria (dato de referencia, constante del dominio)

`{codigo: CAT-01..CAT-06, nombre, requiereCadenaFrio: false}`, con los nombres de `domain.md` §3.3.
Lo expone el puerto `CatalogoCategorias` (research R3, R7).

## Tablas (esquema `don`, migración `001_don.sql`)

| Tabla | Columnas clave | Índices y restricciones |
|---|---|---|
| `don.donacion` | `id text PK`, `donante_id`, `direccion`, `municipio`, `lotes text[]` (ids en el orden enviado), `creada_en`, `publicada_en` | `CHECK (municipio IN ('Funza','Mosquera','Madrid'))`; `CHECK (cardinality(lotes) >= 1)` (I-DON-1) |
| `don.lote` | `id text PK`, `donacion_id text REFERENCES don.donacion`, `donante_id`, `municipio`, `alimento`, `categoria`, `cantidad_total numeric`, `unidad`, `peso_unitario_kg numeric`, `fecha_limite date`, `tipo_fecha`, `limite_utc timestamptz`, `plazo_aprovechamiento`, `ventana_inicio`, `ventana_fin`, `conservacion`, `declaracion_por`, `declaracion_en`, `comprometida`, `consumida`, `no_aprovechada`, `faltante` (`numeric DEFAULT 0`), `disponible numeric GENERATED ALWAYS AS (…) STORED`, `estado`, `motivos text[]`, `alertado`, `recordado`, `creado_en`, `publicado_en` | `CHECK (disponible >= 0)` salvo en `Borrador` (un borrador puede guardar una cantidad inválida con su motivo), `CHECK` de que un `Borrador` no tiene movimientos, `CHECK` de no negativos en los contadores, `CHECK (estado IN (…))`, `CHECK (unidad IN (…))`, cantidades > 0, declaración y `publicado_en` solo si `estado <> 'Borrador'`; índice parcial del catálogo `(municipio, categoria, limite_utc, id) WHERE estado = 'Publicado'`; índice `(donante_id, creado_en)`; índice parcial de la revisión `(limite_utc) WHERE estado = 'Publicado' AND tipo_fecha <> 'estimada' AND NOT (alertado AND recordado)` |
| `don.asignacion` | `id text PK`, `lote_id text REFERENCES don.lote`, `reserva_id`, `clave_idempotencia text`, `cantidad numeric CHECK (> 0)`, `cantidad_entregada`, `cantidad_faltante`, `volvio_al_disponible`, `estado`, `creada_en`, `cerrada_en` | `UNIQUE (reserva_id, clave_idempotencia)`; índice `(lote_id)`; `CHECK (estado IN ('Comprometida','Liberada','Consumida'))` |
| `don.aviso` | `id text PK`, `lote_id`, `donante_id`, `tipo`, `fecha_limite`, `tipo_fecha`, `disponible`, `creado_en` | `UNIQUE (lote_id, tipo)`; índice `(donante_id, creado_en DESC)` |
| `don.solicitud_publicacion` | `organizacion_id`, `clave`, `huella`, `donacion_id`, `creada_en` | `PRIMARY KEY (organizacion_id, clave)` |

- Las llaves foráneas existen solo **dentro** de `don`. `donante_id` y `reserva_id` son texto, sin
  FK (ADR-002).
- Las cantidades son `numeric` en la base y `Decimal` en Python y en JSON (como texto).
- En memoria, los repositorios equivalentes guardan copias inmutables y registran `al_revertir` en
  la unidad de trabajo. El candado del `AlmacenEnMemoria` serializa las transacciones, así que la
  concurrencia en memoria equivale al bloqueo de fila.
