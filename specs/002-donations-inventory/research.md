# Research — DON, Entrega 2

Decisiones técnicas del plan, aprobadas por Kelly el 2026-12-06 (PL-DON-19). Cada una con decisión,
motivo y alternativas. Las reglas vienen de `docs/specs/donations-inventory/domain.md`; aquí solo se
decide cómo se construyen.

## R1. Estructura hexagonal y conexión con `composicion.py`

- **Decisión:**
  - `domain/`: el agregado `Lote` con sus `Asignacion`, la `Donacion`, los value objects
    (`Cantidad`, `FechaLimite`, `VentanaRecogida`), las categorías CAT-01..06 como constante, el
    cálculo de vigencia y elegibilidad (R4) y la regla de alerta. Python puro: los métodos devuelven
    el resultado y los eventos que hay que registrar.
  - `application/`: los puertos `RepositorioLotes`, `RepositorioDonaciones` y `RepositorioAvisos`
    y los casos de uso.
    - `ServicioInventario` **implementa el contrato `GestionInventario`** y recibe la `uow` de
      quien llama.
    - `ServicioPublicacion`, `ServicioCatalogo`, `ServicioLotesDonante` y `ServicioAvisos` abren su
      propia unidad de trabajo.
    - `RevisionAlertas` es la historia 6, P3.
  - `adapters/api.py`: el router HTTP (R3).
  - `adapters/persistence/`: un adaptador SQL que escribe con `uow.conexion` y otro en memoria que
    deshace sus cambios con `uow.al_revertir`, como CUM. Migración `migraciones/001_don.sql`.
  - `composicion.py`:
    - `proveer(deps)` elige los repositorios según `deps.motor` (SQL si hay base y, si no, memoria)
      y **reemplaza `deps.inventario` por `ServicioInventario`**. Además publica el catálogo de
      categorías en `deps.extras["catalogo_categorias"]` (R7). En el entorno `local` sin base
      siembra `lote-demo-1` (40 `unidad` de pan, publicado), como hacía `construir()` con el
      *fake*, para que los quickstart de RES y CUM sigan funcionando.
    - `registrar(app, deps)` monta el router y, si se incluye la historia 6, la tarea horaria (R5).
- **Motivo:** es el esqueleto de la Fase 0 que ya usan RES y CUM (ADR-001, contratos-frontera §4).
  Como `proveer` corre antes que cualquier `registrar`, RES recibe el adaptador real sin cambiar su
  código (SC-005).
- **Alternativas:**
  - Una sola clase con las ramas de memoria y SQL, como `PersistenciaReservas` de RES. Mezcla dos
    implementaciones y complica probar cada una.
  - Implementar `GestionInventario` en `adapters/`. El contrato es de aplicación: su lógica (orden
    de validación, eventos) no depende del almacenamiento.

## R2. Esquema `don`, bloqueo, idempotencia e I-LOT-5

- **Decisión:**
  - **Tablas:**
    - `don.donacion`;
    - `don.lote`, con el municipio copiado de la donación y `limite_utc`, el instante en que el
      lote deja de ser vigente por su fecha límite (R4);
    - `don.asignacion`;
    - `don.aviso`;
    - `don.solicitud_publicacion`, la idempotencia de `POST /donaciones` (R3).

    El detalle está en [data-model.md](data-model.md). Las referencias a organizaciones (IAM) y
    reservas (RES) son texto, sin llaves foráneas fuera de `don` (ADR-002).
  - **I-LOT-5 en la tabla:** el lote guarda los contadores `comprometida`, `consumida`,
    `no_aprovechada` y `faltante`. `disponible` es una columna
    `GENERATED ALWAYS AS (cantidad_total − comprometida − consumida − no_aprovechada − faltante) STORED`
    con `CHECK (disponible >= 0)`. Ningún UPDATE puede dejar el disponible negativo, aunque falle el
    dominio. Una prueba de integración comprueba además que los contadores coinciden con la suma de
    las asignaciones (SC-003).
  - **Bloqueo y orden de validación en `comprometer`:**
    1. `pg_advisory_xact_lock(hashtextextended('don:' || reserva_id || ':' || clave, 0))`:
       serializa dos compromisos con la misma reserva y la misma clave, con el mismo patrón que RES
       usa para sus reintentos.
    2. Buscar `(reserva_id, clave)` en `don.asignacion`. Si existe con el mismo lote y la misma
       cantidad, se devuelve la asignación; si existe con otro lote u otra cantidad,
       `clave_idempotencia_reutilizada` (R7). Si no existe, sigue.
    3. `SELECT … FROM don.lote WHERE id = :id FOR UPDATE`. Si no existe, `lote_no_encontrado`.
    4. Elegibilidad por la hora (R4). Si no es elegible, `lote_no_elegible`.
    5. Cantidad > 0. Si no, `cantidad_invalida`.
    6. Saldo. Si no alcanza, `inventario_insuficiente`.
    7. Insertar la asignación, actualizar los contadores y el estado (`Agotado` si el disponible
       queda en 0) y registrar `InventarioComprometido`.

    Es el mismo orden que `InventarioFake`, para que RES vea los mismos errores (SC-005). El orden
    de los candados es siempre (reserva, clave) → lote, así que no hay interbloqueos. Dos
    compromisos sobre lotes distintos solo comparten un candado si comparten reserva y clave.
  - **`liberar` y `consumir`:** `SELECT … FROM don.asignacion WHERE id = :id FOR UPDATE` y luego el
    lote `FOR UPDATE`, en ese orden. El lote se lee con su vigencia por la hora.
  - **Clave de idempotencia:** `UNIQUE (reserva_id, clave_idempotencia)` en `don.asignacion`
    (I-LOT-7, ajustado en PL-DON-20). La misma clave con otra reserva es una asignación distinta
    (ESC-DON-54).
- **Por qué la clave es única por reserva y no global (PL-DON-20):**
  - Es lo que ya dice el contrato vigente: contratos-frontera §2 («misma clave y misma reserva») y
    `InventarioFake`, que compara `(clave, reserva)`.
  - RES genera un `reserva_id` nuevo por cada reserva y le pasa a DON la `Idempotency-Key` del
    cliente sin acotarla por organización (`reservations_logistics/application/service.py:142`).
    Con una clave única global, dos receptoras que usen la misma clave chocarían en DON. Con la
    clave única por reserva, DON no depende de cómo RES construya la clave.
  - Los reintentos de RES no duplican: su propia idempotencia por (organización, operación, clave)
    devuelve la reserva ya registrada antes de llegar a DON, y si la transacción de RES se revirtió,
    la asignación también.
- **Motivo:** el bloqueo de fila es el que pide el caso borde 1 de `domain.md` §3.4. La columna
  generada convierte I-LOT-5 en una restricción de la base, así que la integridad no depende solo del
  código generado por IA.
- **Alternativas:**
  - Calcular el disponible con `SUM` sobre las asignaciones en cada lectura: más lento para el
    catálogo (NFR-DON-01) y no se puede indexar para el filtro de disponibilidad mínima.
  - Bloqueo optimista con versión: con contención, los reintentos los tendría que hacer RES.
  - UNIQUE global de la clave (la primera versión de este plan, PL-DON-19): más estricta que el
    contrato vigente; con la clave del cliente sin acotar, rechazaría reservas legítimas de otra
    organización y obligaría a cambiar RES.

## R3. API HTTP y puerto de categorías

- **Decisión:** cuatro rutas. El contrato está en [contracts/api.md](contracts/api.md) y el OpenAPI,
  en `docs/architecture/openapi/donations-inventory.json`.

  | Ruta | Quién | Prioridad |
  |---|---|---|
  | `POST /donaciones` (`publicarDonacion`) | Donante con `autorizar(actor, PUBLICAR)` permitido; exige `Idempotency-Key` | P1 |
  | `GET /lotes/propios` (`consultarLotesPropios`) | Perfil `DONANTE`; solo su organización | P1 |
  | `GET /lotes` (`consultarCatalogo`) | Cualquier actor autenticado | P2 |
  | `GET /avisos` (`consultarAvisos`) | Donante (los suyos) o administrador con `autorizar(actor, ADMINISTRAR)` (todos) | P2 |

  - **Validación de la publicación en dos niveles:**
    - Forma (adaptador, 422 para toda la donación): JSON mal formado, tipos, cero lotes (I-DON-1),
      o municipio fuera del piloto (`Funza`, `Mosquera`, `Madrid`).
    - Invariantes (dominio, por lote): el lote queda en `Borrador` con la lista de motivos.
  - **Códigos de motivo por lote:**

    | Código | Regla |
    |---|---|
    | `fecha_limite_vencida` | I-LOT-1 |
    | `categoria_no_admitida` | I-LOT-2 |
    | `plazo_posterior_a_fecha_limite` | I-LOT-3 |
    | `plazo_vencido` | I-LOT-3, ampliado en PL-DON-19 |
    | `ventana_invalida` | I-LOT-4 |
    | `unidad_no_admitida` | §3.1 |
    | `cantidad_invalida` | `cantidadTotal` o `pesoUnitarioKg` ≤ 0 |
    | `declaracion_requerida` | I-LOT-11 |

  - **Idempotencia de la publicación** (aprobada en PL-DON-19):
    - UNIQUE(organización, clave) en `don.solicitud_publicacion`, que guarda la huella SHA-256 del
      cuerpo canónico y el id de la donación.
    - Misma clave y misma huella: **200** con la donación original.
    - Misma clave con otra huella: 409 `clave_idempotencia_reutilizada`.
    - Es el mismo comportamiento de RES (ADR-005).
  - **Catálogo:**
    - Filtros opcionales `municipio`, `categoria` y `disponibleMinimo` (Decimal en texto).
    - Paginación con `pagina` (desde 1) y `tamanoPagina` (por defecto 20, máximo 50).
    - Orden `limite_utc, id` (fecha límite más próxima primero; estable para paginar).
  - **Puerto `CatalogoCategorias`** (P3, solo lectura, sin ruta HTTP):
    `listar() → list[Categoria(codigo, nombre, requiere_cadena_frio)]`, sobre la constante del
    dominio.
- **Motivo:**
  - Las rutas cubren FR-001, FR-004, FR-015 y FR-019. El catálogo no llama a `autorizar` porque no
    hay acción de IAM para consultar: basta con que `deps.obtener_actor` identifique al actor
    (FR-004; un 401 si no lo identifica).
  - Las categorías se guardan como constante, sin tabla, porque en E2 nadie las edita (editarlas es
    del administrador, sin requisito en E2) y así el puerto no necesita base de datos.
- **Alternativas:**
  - `GET /organizaciones/{id}/lotes` para «mis lotes»: obliga a comparar el id de la ruta con el
    del actor, sin ganar nada.
  - Exponer las categorías por HTTP: nadie lo pide y CUM está en el mismo proceso.

## R4. Hora de Colombia, vigencia y elegibilidad

- **Decisión:**
  - Zona fija `COLOMBIA = timezone(timedelta(hours=-5), "COT")`. Colombia no tiene horario de verano.
  - Al publicar se calcula `limite_utc = datetime.combine(fecha_limite + 1 día, 00:00, COLOMBIA)`
    en UTC: la fecha límite vale hasta el final de su día en Colombia. La hora de corte sigue
    `[PENDIENTE: equipo]` en `domain.md` §7; si cambia, solo cambia esta función y una migración
    que recalcule la columna.
  - **Vigente:** estado guardado `Publicado` o `Agotado`, `ahora < plazo_aprovechamiento` y
    `ahora < limite_utc`. **Elegible:** vigente y además `Publicado`. El estado guardado no basta
    nunca (FR-005, ESC-DON-11, ESC-DON-50).
  - `ahora` viene siempre de `deps.reloj()`, se toma una vez por caso de uso y se pasa a SQL como
    parámetro `:ahora`, nunca con `now()`. Así las pruebas controlan la hora, también en PostgreSQL.
- **Motivo:** `zoneinfo("America/Bogota")` necesita `tzdata` en Windows, que no está declarado en
  `pyproject.toml` (agregarlo va por PR). El desfase fijo da el mismo resultado y no tiene
  dependencias. CUM usa la misma regla (su R8), así que la prevalidación no contradice la
  publicación.
- **Alternativas:**
  - Guardar solo la fecha y calcular el fin del día en cada consulta: no se puede indexar ni
    ordenar por la columna.
  - Usar `now()` de la base: rompe las pruebas con hora controlada.

## R5. Revisión horaria de alertas (historia 6, P3)

- **Opciones evaluadas:**

  | Opción | A favor | En contra |
  |---|---|---|
  | A. Comando externo (`python -m rescate.donations_inventory.revision_alertas`) lanzado por cron o por un servicio de Compose | No toca la aplicación | Necesita un planificador que hoy no existe. Agregarlo a `docker-compose.yml` es un cambio compartido (PR), y el cron del host no viaja con el repositorio |
  | B. PR a `shared/` con un registro de tareas periódicas (`deps.tareas`) que `main.py` ejecute | Uniforme para todos los contextos | Edita `main.py` y `shared/` para agregar un contexto, justo lo que el principio II pide evitar; necesita revisión de todo el equipo |
  | **C. Tarea en el *lifespan* del router de DON** | Es el patrón que RES ya usa en `develop` (`reservations_logistics/composicion.py`: `router.lifespan_context`). FastAPI 0.165 fusiona los *lifespan* de los routers incluidos (`_merge_lifespan_context`). No toca `shared/` | Cada proceso de la aplicación corre su propio ciclo |

- **Decisión: C.**
  - `registrar` asigna al router un *lifespan* que corre `RevisionAlertas.ejecutar(deps.reloj())`
    al arrancar y luego cada 3600 s, con `run_in_threadpool`. Captura y registra en el log
    cualquier excepción, como hace RES.
  - El caso de uso también se puede ejecutar a mano con `python -m
    rescate.donations_inventory.revision_alertas`, que sirve como la opción A si el equipo la
    prefiere después.
- **Garantía de «una sola vez» (FR-017), aunque corran varios procesos o una ejecución se solape:**
  1. La consulta de candidatos usa `FOR UPDATE SKIP LOCKED`. Filtra estado `Publicado`, tipo
     `vencimiento` o `duracionMinima`, `disponible > 0`, vigente por la hora, y además
     (`NOT alertado` y `limite_utc − :ahora < 5 días`) o (`NOT recordado` y
     `limite_utc − :ahora < 24 h`).
  2. Cada lote se procesa en su propia unidad de trabajo. Si una ejecución falla a mitad, lo ya
     avisado queda confirmado y lo pendiente sale en la siguiente (ESC-DON-40).
  3. `UPDATE don.lote SET alertado = true WHERE id = :id AND NOT alertado` (y lo mismo con
     `recordado`): si no afecta filas, no se genera aviso.
  4. UNIQUE(`lote_id`, `tipo`) en `don.aviso` como última defensa.

  Con una revisión por hora, un aviso llega como máximo unas 2 h después de su condición, aunque
  falle una ejecución (NFR-DON-02).
- **Si P3 no alcanza:** `registrar` no monta el *lifespan* y no existe `RevisionAlertas`. La alerta
  al publicar (historia 5) no depende de ella.

## R6. Pruebas y trazabilidad: docstrings y un subconjunto con pytest-bdd

- **Decisión:**
  - Pruebas pytest normales. Cada prueba de un escenario se llama `test_esc_don_NN_<qué_prueba>` y
    la primera línea de su docstring lleva las etiquetas del `.feature`:
    `"""ESC-DON-08 @RF-DON-02 @RN-02 @RN-08 — …"""`.
  - Una prueba propia, `tests/donations_inventory/test_trazabilidad.py`:
    - lee `docs/specs/donations-inventory/scenarios.feature` y la lista de ESC del alcance de E2;
    - comprueba que cada uno tenga al menos una prueba cuyo docstring empiece con su ID;
    - comprueba que esa prueba lleve las mismas etiquetas `@RF` (SC-008).

    No agrega marcadores a `pyproject.toml`, que es un archivo compartido.
  - **Alcance de E2:**
    - historias 1 a 5: ESC-DON-01 a 22, 41, 42 y 44 a 54, y ESC-DON-23 en su parte de plataforma;
    - historia 6 (P3): ESC-DON-24 a 26 y 40.
  - Quedan fuera los escenarios de correo, cierre, vencimiento, retiro y extensión (Supuestos de la
    spec). ESC-DON-36 a 39 son NFR: se miden aparte y no se inventan resultados.
  - **Niveles de prueba:**
    - dominio puro;
    - aplicación con `UnidadDeTrabajoEnMemoria`;
    - HTTP con `TestClient` sobre `create_app`;
    - integración con PostgreSQL (`@pytest.mark.integracion`): concurrencia de ESC-DON-09 con
      hilos y conexiones reales, la columna generada de I-LOT-5 y el reintento tras la reversión
      (ESC-DON-42).
  - **SC-005:** las pruebas de RES en `tests/reservations_logistics/` se ejecutan también con
    `deps.inventario` igual al `ServicioInventario` en memoria, sin cambiar el código de RES.
- **Actualización del 7-dic (fase 10 de tasks.md, opción B):** pytest-bdd entró a `pyproject.toml`
  con la PR #16 de IAM. Desde entonces conviven dos formas:
  - **BDD ejecutable** para un subconjunto representativo de RF-DON-01 a RF-DON-04: ESC-DON-01 y 48
    (RF-DON-01), ESC-DON-08 y 13 (RF-DON-02), ESC-DON-14 (RF-DON-03) y ESC-DON-18 (RF-DON-04), en
    `tests/donations_inventory/bdd/test_don_bdd.py`. Cada `@scenario` lee el texto de
    `docs/specs/donations-inventory/scenarios.feature` tal como está (no se adapta a los pasos) y
    el `conftest.py` de esa carpeta convierte sus etiquetas en marcas (`-m RF_DON_02`), con el
    mismo patrón de `tests/identity_access/bdd/`. Los pasos usan la aplicación de DON en memoria
    con la hora de los «Antecedentes»; nada de SQL ni de otros contextos.
  - **Docstrings con trazabilidad** para todo el alcance de E2, incluidos esos seis escenarios. Las
    pruebas con docstring y `test_trazabilidad.py` **no se borran**: siguen siendo las que exigen
    cobertura completa (SC-008). `test_trazabilidad.py` solo mira los `test_*.py` de
    `tests/donations_inventory/`, no la subcarpeta `bdd/`.
  - Migrar el resto de escenarios a pytest-bdd queda como mejora posterior, no como requisito de E2.
- **Alternativas:**
  - Marcadores `@pytest.mark.esc("ESC-DON-08")`: hay que registrarlos en `pyproject.toml`
    (compartido) o aceptar avisos.
  - Esperar a pytest-bdd: bloquearía P1.

## R7. Cambios de contrato que van por PR a `shared/`

| PR | Contenido | Revisa | Mientras tanto |
|---|---|---|---|
| **PR-1** clave reutilizada | `ClaveIdempotenciaReutilizada(Conflicto)`, código `clave_idempotencia_reutilizada`, en `contratos/inventario.py`. `InventarioFake.comprometer` la lanza si la clave existe para la misma reserva con otro lote u otra cantidad (hoy devuelve la asignación original aunque cambien). Prueba en `tests/shared/test_fakes_contratos.py`. Fila en contratos-frontera §2 | Jose (consume) | DON define la misma clase en `donations_inventory/domain/errores.py`, con el mismo código y la misma categoría (409). Cuando se fusione el PR, la importa de `shared` y borra la local. HTTP responde igual en los dos casos |
| **PR-2** `CatalogoCategorias` | `contratos/categorias.py`: `Categoria` (dataclass congelada: `codigo`, `nombre`, `requiere_cadena_frio`) y el `Protocol` con `listar()`. Fila en la tabla de contratos-frontera | David (consume) | DON publica la implementación en `deps.extras["catalogo_categorias"]` (el campo existe para esto, contratos-frontera §4). CUM puede usarla sin el tipo o seguir con su lista provisional |

- **Motivo:** el principio IV de la constitución exige PR con revisión de quien implementa y de
  quien consume. Ninguno de los dos PR bloquea P1 ni P2.
- **No requiere PR:** `cantidad_invalida` ya existe como `DatosInvalidos("cantidad_invalida")`. Los
  eventos `LotePublicado`, `InventarioComprometido`, `InventarioLiberado`, `InventarioConsumido` y
  `AlertaVencimientoEmitida` ya están en el catálogo v1 con sus campos obligatorios (ver
  [contracts/eventos.md](contracts/eventos.md)).

## R8. Alertas al publicar y bandeja de avisos (historia 5, P2)

- **Decisión:**
  - `Lote.publicar(ahora)` aplica la regla de I-LOT-10: tipo `vencimiento` o `duracionMinima`,
    disponible > 0 y `limite_utc − ahora < 5 días`. Si se cumple, marca `alertado = true` y
    devuelve el aviso.
  - En la misma transacción que la publicación se inserta el aviso en `don.aviso` y se registra
    `AlertaVencimientoEmitida` con `tipoAlerta = "alertaVencimiento"`.
  - El recordatorio de la historia 6 usa `tipoAlerta = "recordatorioFinal"`.
  - Cada aviso es una sola fila con el `donante_id`, sin una fila por destinatario:
    - el donante ve las filas de su organización;
    - el administrador las ve todas (FR-015).
  - No hay estado «leído» (no lo pide la spec).
- **Motivo:** la alerta queda atómica con la publicación y nunca la bloquea, porque no depende de
  servicios externos. Sin correo en E2 (Supuestos), la bandeja es el canal principal de
  `domain.md` §5.1.
- **Alternativa:** una fila por destinatario. Obligaría a conocer en DON a los administradores, y
  esa lista es de IAM.

## R9. Observabilidad y errores

- `logging.getLogger(__name__)` con sucesos cortos y datos en `extra`:
  - `don_lote_publicado` y `don_lote_en_borrador`, con sus motivos;
  - `don_inventario_comprometido`;
  - `don_revision_alertas`, con el número de candidatos y de avisos;
  - `don_revision_alertas_fallo`.

  Nunca se registran tokens ni datos del actor más allá de los ids.
- El dominio y la aplicación lanzan subclases de `shared.errores`. Los rechazos por lote **no** son
  excepciones: van en la respuesta de publicación.
- Ante una caída de PostgreSQL responden las piezas de la Fase 0 (503 rápido, `/salud/lista`). Un
  reintento de `comprometer` o de `POST /donaciones` con la misma clave no duplica (ESC-DON-38).
