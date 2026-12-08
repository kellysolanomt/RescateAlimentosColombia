---

description: "Lista de tareas de DON para la Entrega 2"
---

# Tareas: Donaciones e inventario (DON) — Entrega 2

**Entrada**: documentos de diseño de `specs/002-donations-inventory/`: [plan.md](plan.md),
[spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md),
[contracts/](contracts/) y [quickstart.md](quickstart.md). Incluye el ajuste de idempotencia de
`comprometer` por `(reserva_id, clave_idempotencia)` (PL-DON-20).

**Pruebas**: se piden explícitamente. La constitución (principio I) y `AGENTS.md` §8 exigen que cada
RF del MVP tenga al menos una prueba que remita a su escenario. En cada historia se escriben
**primero las pruebas** (deben fallar) y después la implementación.

**Convención de las pruebas (research R6):**
- BDD ejecutable con pytest-bdd para el subconjunto de la fase 10 (ESC-DON-01, 48, 08, 13, 14 y 18)
  en `tests/donations_inventory/bdd/`, sobre el texto de `scenarios.feature` sin cambios;
- para todo el alcance (incluidos esos seis), cada prueba de un escenario se llama `test_esc_don_NN_<qué_prueba>`;
- la primera línea de su docstring copia las etiquetas del escenario en
  `docs/specs/donations-inventory/scenarios.feature`, empezando por el ID:
  `"""ESC-DON-08 @RF-DON-02 @RN-02 @RN-08 — …"""`;
- las pruebas unitarias, de aplicación y HTTP corren sin base de datos (`UnidadDeTrabajoEnMemoria`,
  `TestClient`); las de PostgreSQL llevan `@pytest.mark.integracion` y usan el *fixture* `url_bd`
  de `tests/conftest.py` (`DATABASE_URL`).

**Límites del cambio:** solo se crean o editan archivos bajo `src/rescate/donations_inventory/` y
`tests/donations_inventory/` (y la documentación de DON). No se editan `src/rescate/main.py`,
`src/rescate/shared/`, `pyproject.toml` ni otros contextos. Lo que depende de un PR a `shared/` o
de otro dueño va como **tarea de coordinación** (sin código en esta rama), con el sustituto local
que definió el plan (research R7).

**Organización:** por historia de usuario, en el orden de construcción del plan. Hay dos puntos de
parada. US4 (P3) va antes del punto de parada 2 porque RF-DON-11 es `MVP`; US6 (P3) se puede omitir
sin romper nada de lo anterior.

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: se puede hacer en paralelo (otro archivo y sin dependencias pendientes).
- **[USn]**: historia de usuario de `spec.md` a la que pertenece la tarea.
- Las citas `data-model.md` → `Entidad.campo` remiten a la regla canónica del campo; no se repite
  aquí salvo cuando la tarea la acota.

---

## Fase 1: Preparación

**Propósito**: dejar el esqueleto del paquete y la prueba de trazabilidad que acompaña a todas las
historias.

- [X] T001 Crear el esqueleto que falta según plan.md («Project Structure»): `src/rescate/donations_inventory/adapters/persistence/__init__.py`, la carpeta `src/rescate/donations_inventory/adapters/persistence/migraciones/` y la carpeta `tests/donations_inventory/` **con** `__init__.py` (corregido al implementar: sin él, pytest no puede importar `test_composicion.py` y `test_integracion_postgres.py`, que ya existen en otras carpetas de `tests/`). No crear todavía `composicion.py`: se crea en US1 para no cambiar `deps.inventario` antes de tiempo.
- [X] T002 [P] Escribir `tests/donations_inventory/test_trazabilidad.py` (research R6, SC-008): lee `docs/specs/donations-inventory/scenarios.feature`, extrae de cada `@ESC-DON-NN` sus etiquetas `@RF-…`/`@NFR-…`/`@RN-…`, y comprueba que cada ESC del alcance tenga al menos una prueba en `tests/donations_inventory/` cuyo docstring empiece con su ID y lleve las mismas etiquetas. El alcance se define por historia en un diccionario (`US1`: ESC-DON-08..20, 41, 42, 54; `US2`: 01..07, 44, 45, 47, 48, 49, 53; `US3`: 21, 22, 46, 50, 51; `US5`: 23; `US4`: 52; `US6`: 24, 25, 26, 40) y una constante `HISTORIAS_IMPLEMENTADAS = set()` que se amplía al cerrar cada historia. Con el conjunto vacío la prueba pasa.

---

## Fase 2: Base (bloquea todas las historias)

**Propósito**: dominio, puertos, repositorios y migración 001 del esquema `don` (plan, «Orden de
construcción», fase 1).

**⚠️ CRÍTICO**: ninguna historia empieza hasta terminar esta fase.

### Pruebas de la base (primero; deben fallar)

- [X] T003 [P] Escribir `tests/donations_inventory/test_dominio.py` (Python puro, sin uow): `limite_utc` en hora de Colombia al final del día (research R4); `vigente(ahora)` y `elegible(ahora)` según data-model.md «Vigencia y elegibilidad», incluido un lote con estado guardado `Publicado` y plazo cumplido; I-LOT-5 (`disponible` derivado) tras cada transición de data-model.md «Transiciones en E2» (T1, T1′, T2, T3, T4, T8/T12 por la hora, consumir); cada código de motivo de research R3 producido por `Lote` al publicar; la regla de alerta de research R8 (tipo, disponible > 0, < 5 días; `estimada` nunca); y la comparación de idempotencia de una `Asignacion` (misma reserva y clave: mismo lote y cantidad → reintento; otro lote u otra cantidad → conflicto).
- [X] T004 [P] Escribir `tests/donations_inventory/test_repositorios.py` (memoria, sin base): guardar y leer donación, lote, asignación y solicitud de publicación; buscar la asignación por `(reserva_id, clave)`; y comprobar que, si la unidad de trabajo se revierte, los repositorios en memoria deshacen sus cambios (`al_revertir`).
- [X] T005 [P] Escribir en `tests/donations_inventory/test_integracion_postgres.py` las pruebas `@pytest.mark.integracion` de la base: `aplicar(motor)` crea el esquema `don`; un `UPDATE don.lote SET comprometida = cantidad_total + 1` falla por `CHECK (disponible >= 0)` (I-LOT-5 en la base); `UNIQUE (reserva_id, clave_idempotencia)` rechaza el duplicado pero admite la misma clave con otra reserva; `CHECK` de municipio; y la ida y vuelta de los repositorios SQL dentro de `UnidadDeTrabajoSql`.

### Implementación de la base

- [X] T006 [P] Crear `src/rescate/donations_inventory/domain/tiempo.py`: `COLOMBIA` (UTC−5 fijo) y `limite_utc(fecha)` (research R4; data-model.md → `Lote.limiteUtc`). Sin `zoneinfo`.
- [X] T007 [P] Crear `src/rescate/donations_inventory/domain/categorias.py`: dataclass congelada `Categoria(codigo, nombre, requiere_cadena_frio)` y la constante CAT-01..CAT-06 con los nombres de `docs/specs/donations-inventory/domain.md` §3.3 (data-model.md → `Categoria.codigo`, `Categoria.nombre`, `Categoria.requiereCadenaFrio`).
- [X] T008 [P] Crear `src/rescate/donations_inventory/domain/errores.py`: `ClaveIdempotenciaReutilizada(Conflicto)` con código `clave_idempotencia_reutilizada` (sustituto local del PR-1, research R7), con un comentario que diga que se borra al fusionarse el PR-1. Los demás errores del puerto se importan de `rescate.shared.contratos.inventario`, no se duplican.
- [X] T009 [P] Crear `src/rescate/donations_inventory/domain/donacion.py`: `PuntoRecogida`, municipios del piloto y `Donacion` (data-model.md → `Donacion.id`, `Donacion.donanteId`, `Donacion.puntoRecogida`, `Donacion.lotes`, `Donacion.publicadaEn`), con I-DON-1 (al menos un lote).
- [X] T010 Crear `src/rescate/donations_inventory/domain/lote.py` (depende de T006–T008): `Lote` y `Asignacion` con sus value objects (`Cantidad`, `FechaLimite`, `VentanaRecogida`) y los campos de data-model.md → `Lote.*` y `Asignacion.*` (en especial `Lote.unidad`, `Lote.categoria`, `Lote.alimento`, `Lote.cantidadTotal`, `Lote.pesoUnitarioKg`, `Lote.fechaLimite`, `Lote.tipoFecha`, `Lote.estado`, `Lote.plazoAprovechamiento`, `Lote.ventanaRecogida`, `Lote.declaracion`, `Lote.motivos`, los contadores `Lote.comprometida`/`consumida`/`noAprovechada`/`faltante`, `Lote.disponible` derivado, `Asignacion.claveIdempotencia`, `Asignacion.cantidad`, `Asignacion.estado`); `publicar(ahora)` con los motivos de research R3 y la regla de alerta de R8; `vigente`/`elegible`; `comprometer`, `liberar` y `consumir` según la tabla de transiciones. Python puro: los métodos devuelven el resultado y los datos de los eventos; las cantidades son `Decimal`.
- [X] T011 [P] Escribir `src/rescate/donations_inventory/adapters/persistence/migraciones/001_don.sql` con las cinco tablas de data-model.md «Tablas»: `don.donacion`, `don.lote` (columna generada `disponible` y sus `CHECK`, índice parcial del catálogo, índice `(donante_id, creado_en)` e índice parcial de la revisión), `don.asignacion` (`UNIQUE (reserva_id, clave_idempotencia)`), `don.aviso` (`UNIQUE (lote_id, tipo)`) y `don.solicitud_publicacion`. Incluye desde ya `don.aviso` y el índice de la revisión, porque un archivo aplicado no se edita (AGENTS.md §8). Sin FK fuera de `don`.
- [X] T012 Crear `src/rescate/donations_inventory/application/puertos.py` (depende de T009, T010): `RepositorioLotes` (el agregado `Lote` con sus `Asignacion`: obtener, obtener para actualizar, guardar, buscar una asignación por `(reserva_id, clave)` y por id para actualizar, y listar por donante), `RepositorioDonaciones` y `RepositorioSolicitudes` para `SolicitudPublicacion`; son los tres repositorios de research R1 más la idempotencia de la publicación. Todos reciben la `uow` de quien llama y la hora `ahora` como parámetro, nunca la leen solos. `RepositorioAvisos` y la consulta de catálogo se agregan en US5 y US3.
- [X] T013 Implementar los puertos de T012 en `src/rescate/donations_inventory/adapters/persistence/memoria.py` sobre el `AlmacenEnMemoria` de la Fase 0: copias inmutables y `uow.al_revertir` para deshacer (como CUM). Hace pasar T004.
- [X] T014 Implementar los puertos de T012 en `src/rescate/donations_inventory/adapters/persistence/sql.py` con SQLAlchemy Core sobre `uow.conexion`: `pg_advisory_xact_lock` por `(reserva_id, clave)`, `SELECT … FOR UPDATE` de lote y asignación en el orden de research R2, `:ahora` como parámetro (nunca `now()`), `numeric` ↔ `Decimal`, tablas calificadas con `don.` y sin SQL armado con f-strings (ver RH-DON-02). Hace pasar T005.
- [X] T015 Ejecutar `uv run pytest tests/donations_inventory` (y, con `DATABASE_URL`, `uv run pytest -m integracion tests/donations_inventory`) y `python skills/hexagonal-guard/scripts/hexagonal_guard.py`; corregir hasta que T003–T005 pasen y haya 0 violaciones.

**Punto de control**: dominio y persistencia listos; las historias pueden empezar.

---

## Fase 3: Historia 1 — RES compromete, libera y consume inventario real (Prioridad: P1) 🎯 MVP

**Objetivo**: `ServicioInventario` implementa `GestionInventario` y `proveer(deps)` lo pone en
`deps.inventario` en lugar del *fake* (FR-006..FR-012).

**Prueba independiente**: sembrar lotes publicados directamente en el repositorio y ejecutar las tres
operaciones con una unidad de trabajo de prueba, sin RES ni HTTP; más la concurrencia contra
PostgreSQL.

### Pruebas de la historia 1 (primero; deben fallar)

- [X] T016 [P] [US1] Escribir en `tests/donations_inventory/test_inventario.py` las pruebas de `comprometer` con `UnidadDeTrabajoEnMemoria`: ESC-DON-08, 09 (dos hilos sobre el almacén en memoria), 10, 11, 12, 13 y 54; los casos borde `cantidad_invalida` (0 y negativa) y `lote_no_encontrado`; el orden de validación de contracts/puertos.md; y, en cada una, I-LOT-5 tras la operación (SC-003) y exactamente un `InventarioComprometido` o ninguno en el rechazo y el reintento (SC-002, SC-004). El conflicto de ESC-DON-13 se verifica por el código `clave_idempotencia_reutilizada`, no por la clase.
- [X] T017 [US1] Escribir en `tests/donations_inventory/test_inventario.py` (después de T016, mismo archivo) las pruebas de `liberar` y `consumir`: ESC-DON-14, 15 y 16 (los dos últimos con el lote no vigente por la hora y el estado guardado aún `Publicado`/`Agotado`, porque E2 no tiene `Cerrado` ni `Vencido`), 17, 18, 19, 20, 41 y 42 (falla de quien llama después de consumir: se revierte y la asignación sigue `Comprometida`, sin evento); los casos borde `asignacion_no_encontrada`, lote `Agotado` vigente que admite consumir y que al liberar vuelve a `Publicado` (T4); con SC-003 y SC-004 en cada una.
- [X] T018 [P] [US1] Agregar a `tests/donations_inventory/test_integracion_postgres.py` (`@pytest.mark.integracion`) la **prueba de concurrencia de `comprometer` contra PostgreSQL** (caso borde 1, SC-001, ESC-DON-09): dos hilos con conexiones reales y una barrera comprometen 30 y 20 sobre un lote de 40; resultado: una asignación, un `inventario_insuficiente`, `disponible = 10` y la suma de asignaciones `Comprometida` igual a `comprometida` (SC-003). Agregar también ESC-DON-42 con `UnidadDeTrabajoSql` (reversión real) y dos compromisos concurrentes con la misma reserva y clave (un solo `INSERT`). Además: (a) después de una reversión, un reintento con la misma `(reserva, clave)` crea una sola asignación (ESC-DON-38, la parte automatizable del caso borde «caída de PostgreSQL»); (b) dos compromisos concurrentes sobre lotes distintos de la misma donación terminan los dos sin esperar al otro (caso borde de `domain.md` §6).
- [X] T019 [P] [US1] Escribir `tests/donations_inventory/test_res_con_inventario_real.py` (**SC-005**): construir `deps` con `construir(cfg)` y `create_app(cfg, deps)`, de modo que `proveer` de DON ponga `ServicioInventario` en `deps.inventario`; sembrar un lote `Publicado` con los repositorios de DON; y recorrer por HTTP los flujos que hoy prueba `tests/reservations_logistics/test_composicion.py` (reserva, reintento con la misma clave, recogida con faltante, confirmación de recepción, reversión cuando falla el *outbox*) más cancelación y expiración, comprobando los contadores del lote en DON y el 409 `inventario_insuficiente`. Una variante `@pytest.mark.integracion` hace lo mismo con PostgreSQL. No se edita ningún archivo de RES.
- [X] T020 [P] [US1] Escribir `tests/donations_inventory/test_composicion.py`: tras `create_app`, `deps.inventario` es un `ServicioInventario`; sin `DATABASE_URL` usa los repositorios en memoria y con motor, los SQL; en `entorno="local"` sin base existe `lote-demo-1` (40, publicado) y en `entorno="pruebas"`, no.

### Implementación de la historia 1

- [X] T021 [US1] Crear `src/rescate/donations_inventory/application/inventario.py` con `ServicioInventario`, que implementa `GestionInventario` de `rescate.shared.contratos.inventario` sin cambiar su firma: recibe la `uow` de RES, toma `ahora` de `deps.reloj` una vez por operación, sigue el orden de validación de research R2 y contracts/puertos.md, usa la idempotencia de data-model.md → `Asignacion.claveIdempotencia` (acotada a la reserva) y `Asignacion.cantidad`, data-model.md → `Asignacion.cantidadEntregada` y `Asignacion.cantidadFaltante` (solo al consumir) y `Asignacion.volvioAlDisponible` (solo al liberar), actualiza data-model.md → `Lote.comprometida`, `Lote.consumida`, `Lote.noAprovechada`, `Lote.faltante` y `Lote.estado`, y registra `InventarioComprometido`, `InventarioLiberado` e `InventarioConsumido` con `uow.registrar_evento` y los campos de contracts/eventos.md (incluido `donanteId`). Logs de research R9 con datos en `extra`. Hace pasar T016–T018.
- [X] T022 [US1] Crear `src/rescate/donations_inventory/composicion.py` con `proveer(deps)`: elige repositorios SQL si `deps.motor` no es `None` y en memoria si no; reemplaza `deps.inventario` por `ServicioInventario`; y en `entorno == "local"` sin base siembra `lote-demo-1` (research R1). `registrar(app, deps)` queda sin rutas hasta US2. Hace pasar T019 y T020.
- [ ] T023 [US1] **Coordinación con Jose (sin código en esta rama) — PR-1 a `shared/`** (research R7): Jose revisa un PR aparte que agrega `ClaveIdempotenciaReutilizada` a `src/rescate/shared/contratos/inventario.py`, hace que `InventarioFake.comprometer` en `src/rescate/shared/fakes.py` la lance con la misma reserva y clave pero otro lote u otra cantidad, agrega su prueba en `tests/shared/test_fakes_contratos.py` y la fila en `docs/architecture/contratos-frontera.md` §2. Mientras no se fusione rige el sustituto de T008. Al fusionarse: importar la clase de `shared` en `src/rescate/donations_inventory/application/inventario.py` y borrar la local de `src/rescate/donations_inventory/domain/errores.py`. En el mismo mensaje, avisar a Jose la decisión de I-LOT-4 (P-DON-05, punto 2).
- [X] T024 [US1] **Coordinación con Jose (sin código en esta rama) — siembra de las pruebas de RES**: `tests/reservations_logistics/test_composicion.py` siembra lotes con la API propia del *fake* (`deps.inventario.agregar_lote(...)` antes de `create_app` y `deps.inventario.lotes[...]` después). En cuanto exista `proveer` de DON (T022), `create_app` reemplaza el *fake* y esas pruebas dejan de encontrar el lote. Confirmarlo con `uv run pytest tests/reservations_logistics`. `[PENDIENTE: Kelly y Jose]` decidir cómo siembran esas pruebas con el adaptador real (p. ej. publicar por `POST /donaciones` o sembrar por los repositorios de DON); el código de producción de RES no cambia en ninguna opción (SC-005). Es Jose quien edita su carpeta; DON no fusiona a `develop` hasta resolverlo. **Actualización 2026-12-07:** tras fusionar `develop` (CUM, PR #12) el mismo patrón aparece en `tests/compliance_traceability/test_api.py` (2 pruebas) y `test_integracion_postgres.py` (1), de David, y en la rama sin fusionar `feature/identity-access-e2` (`tests/identity_access/bdd/test_iam_bdd.py`), de Yeiner. La decisión es la misma para los tres contextos: `[PENDIENTE: Kelly con Jose, David y Yeiner]`. **Decisión 2026-12-07 (Jose y David):** opción 1, publicar por `POST /donaciones` y leer el saldo por `GET /lotes/propios`. Kelly agrega las *fixtures* `publicar_lote` y `lote_del_donante` en `tests/conftest.py` y, a pedido de David, adapta las 3 pruebas de CUM en la misma rama. Jose adapta las 3 de RES sobre esta rama. Yeiner aceptó que Kelly adapte en esta rama las 7 de IAM (`test_actor_integrado.py` y `bdd/test_iam_bdd.py`), hecho tras fusionar su PR #16. **Cerrada el 8-dic:** Jose no podía continuar y el equipo pidió que Kelly adaptara las 3 de RES; con eso pasan las 425 pruebas con PostgreSQL.
- [X] T025 [US1] Agregar `US1` a `HISTORIAS_IMPLEMENTADAS` en `tests/donations_inventory/test_trazabilidad.py` y ejecutar `uv run pytest tests/donations_inventory`.

**Punto de control**: DON ya es el inventario real; las pruebas de DON (memoria e integración) pasan.

---

## Fase 4: Historia 2 — El donante publica una donación con sus lotes (Prioridad: P1)

**Objetivo**: `POST /donaciones` lote por lote, con motivos e idempotencia por `Idempotency-Key`, y
`GET /lotes/propios` (FR-001..FR-003, FR-011, FR-019).

**Prueba independiente**: publicar con `AutorizacionFake` y verificar estado, motivos y
`LotePublicado`, sin CUM.

### Pruebas de la historia 2 (primero; deben fallar)

- [X] T026 [P] [US2] Escribir en `tests/donations_inventory/test_publicacion.py` (aplicación, memoria) ESC-DON-01, 02, 03, 04, 05, 06, 07 (sin ningún puerto de CUM en `deps`), 44, 45, 48, 49 (IAM niega: 403 con el motivo y nada creado) y 53; el caso «todos los lotes inválidos» (donación sin `publicadaEn`, sin eventos); la idempotencia de data-model.md «SolicitudPublicacion» (misma clave y cuerpo → la donación original; otro cuerpo → `clave_idempotencia_reutilizada`); IAM no disponible → `autorizacion_no_disponible`; y los campos de `LotePublicado` de contracts/eventos.md.
- [X] T027 [US2] Escribir en `tests/donations_inventory/test_publicacion.py` (después de T026, mismo archivo) ESC-DON-47: el donante ve sus dos lotes con cantidades y motivo; otra organización no ve ninguno.
- [X] T028 [P] [US2] Escribir `tests/donations_inventory/test_api.py` con `TestClient(create_app(cfg, deps))` para `POST /donaciones` y `GET /lotes/propios` según contracts/api.md: 201 y luego 200 con la misma clave, 409 con otro cuerpo, falta de `Idempotency-Key`, 422 (cuerpo fuera de esquema, `lotes` vacío, municipio fuera del piloto, fechas mal formadas), 401 sin actor, 403 por perfil, paginación (`tamanoPagina` 1..50) y cantidades como texto.

### Implementación de la historia 2

- [X] T029 [US2] Crear `src/rescate/donations_inventory/application/publicacion.py` con `ServicioPublicacion`: `autorizar(actor, PUBLICAR).exigir()` para toda la donación (FR-002); idempotencia con la huella SHA-256 del cuerpo canónico (data-model.md → `SolicitudPublicacion.huella`, `SolicitudPublicacion.clave`, `SolicitudPublicacion.organizacionId`); crea la `Donacion` (data-model.md → `Donacion.puntoRecogida`, `Donacion.lotes`, `Donacion.publicadaEn`) y evalúa cada `Lote` por separado, con data-model.md → `Lote.publicadoEn` (nulo en los lotes que quedan en `Borrador`); registra un `LotePublicado` por lote `Publicado`, todo en una unidad de trabajo; no llama a CUM (FR-003). Devuelve `alertaVencimiento = False` hasta US5. Hace pasar T026.
- [X] T030 [US2] Crear `src/rescate/donations_inventory/application/consultas.py` con `ServicioLotesDonante` (FR-019): solo perfil `DONANTE` y `donanteId = actor.organizacion_id`, todos los estados, orden por `creadoEn` descendente, `vigente` calculado con `deps.reloj`. Hace pasar T027.
- [X] T031 [US2] Crear `src/rescate/donations_inventory/adapters/api.py` con el router: modelos Pydantic de contracts/api.md (Decimal como texto), `POST /donaciones` (`publicarDonacion`, 201/200 según sea nuevo o reintento) y `GET /lotes/propios` (`consultarLotesPropios`); las validaciones de forma dan 422 para toda la donación (research R3).
- [X] T032 [US2] En `src/rescate/donations_inventory/composicion.py`, hacer que `registrar(app, deps)` monte el router de T031. Hace pasar T028.
- [X] T033 [US2] Agregar `US2` a `HISTORIAS_IMPLEMENTADAS` en `tests/donations_inventory/test_trazabilidad.py` y ejecutar `uv run pytest tests/donations_inventory`.

---

## 🛑 PUNTO DE PARADA 1 — MVP mínimo para la integración (Fase 2 del plan del equipo)

Con US1 y US2, DON está listo para integrarse esta noche con RES: inventario real detrás de
`GestionInventario`, publicación y «mis lotes». Lo que sigue (US3 a US6) no es necesario para la
integración.

- [X] T034 Verificación de `AGENTS.md` §8 («Antes de un PR»), sin errores: `uv run ruff check src tests`, `uv run ruff format --check src tests`, `uv run pytest` (toda la suite, no solo DON) y `python skills/hexagonal-guard/scripts/hexagonal_guard.py` con **0 violaciones** (los avisos se revisan a mano). Con `DATABASE_URL`, además `uv run pytest -m integracion tests/donations_inventory`. Si fallan pruebas de `tests/reservations_logistics/`, es lo previsto en T024: no se fusiona hasta resolverlo con Jose.
- [X] T035 Recorrer `specs/002-donations-inventory/quickstart.md` §1 y §2, pasos 1 a 5, y anotar lo observado para la bitácora.
- [ ] T036 Abrir el PR `feature/donations-inventory-sdd` → `develop` (revisa Jose, según AGENTS.md §6) solo con T023 avisado y T024 resuelto.

---

## Fase 5: Historia 3 — La receptora consulta el catálogo priorizado (Prioridad: P2)

**Objetivo**: `GET /lotes` con los lotes elegibles por la hora, filtrados y ordenados por fecha
límite (FR-004, FR-005).

**Prueba independiente**: sembrar lotes en distintos estados, municipios y fechas y comparar el
resultado y su orden.

### Pruebas de la historia 3 (primero; deben fallar)

- [X] T037 [P] [US3] Escribir `tests/donations_inventory/test_catalogo.py` (aplicación, memoria): ESC-DON-21, 22 (en E2: `Borrador` y lotes no vigentes por la hora, porque no hay `Cerrado`, `Vencido` ni `Retirado`), 46, 50 y 51; orden por `limiteUtc` y luego `loteId` sin importar el tipo de fecha; y paginación estable.
- [X] T038 [P] [US3] Agregar a `tests/donations_inventory/test_api.py` las pruebas HTTP de `GET /lotes`: 200 para receptora, donante y administrador; 401 sin actor; 422 por municipio fuera del piloto, `disponibleMinimo` ≤ 0 y `tamanoPagina` > 50.

### Implementación de la historia 3

- [X] T039 [US3] Agregar a `RepositorioLotes` en `src/rescate/donations_inventory/application/puertos.py` la consulta del catálogo: elegibles a `ahora`, `disponible > 0`, filtros opcionales (data-model.md → `Lote.municipio`, `Lote.categoria`, `Lote.disponible`), página y total.
- [X] T040 [P] [US3] Implementar la consulta de T039 en `src/rescate/donations_inventory/adapters/persistence/memoria.py`.
- [X] T041 [P] [US3] Implementar la consulta de T039 en `src/rescate/donations_inventory/adapters/persistence/sql.py`, apoyada en el índice parcial del catálogo de `001_don.sql`, con `:ahora` como parámetro y `ORDER BY limite_utc, id`.
- [X] T042 [US3] Agregar `ServicioCatalogo` a `src/rescate/donations_inventory/application/consultas.py`: cualquier actor autenticado, sin `autorizar` (research R3). Hace pasar T037.
- [X] T043 [US3] Agregar `GET /lotes` (`consultarCatalogo`) a `src/rescate/donations_inventory/adapters/api.py` según contracts/api.md (incluye `direccion` de la donación). Hace pasar T038.
- [X] T044 [US3] Agregar `US3` a `HISTORIAS_IMPLEMENTADAS` en `tests/donations_inventory/test_trazabilidad.py` y ejecutar `uv run pytest tests/donations_inventory`.

---

## Fase 6: Historia 5 — Alerta de vencimiento al publicar y bandeja de avisos (Prioridad: P2)

**Objetivo**: la alerta al publicar en la misma transacción, la tabla `don.aviso` y `GET /avisos`
(FR-014, FR-015).

**Prueba independiente**: publicar lotes con distintos tipos y fechas límite y revisar la bandeja del
donante y del administrador y los eventos, sin correo.

### Pruebas de la historia 5 (primero; deben fallar)

- [X] T045 [P] [US5] Escribir `tests/donations_inventory/test_avisos.py` (aplicación, memoria): ESC-DON-23 en su parte de plataforma (aviso en la bandeja del donante y del administrador y `AlertaVencimientoEmitida` con `tipoAlerta = "alertaVencimiento"`); tipo `estimada` a menos de 5 días sin alerta; más de 5 días sin alerta y con `alertado` falso; el donante ve solo los avisos de su organización y el administrador con `ADMINISTRAR` permitido, todos; otro perfil → `perfil_incompatible`; y la alerta no impide publicar.
- [X] T046 [P] [US5] Agregar a `tests/donations_inventory/test_api.py` las pruebas HTTP de `GET /avisos` (200 donante y administrador, 403, 401, paginación) y de `alertaVencimiento: true` en la respuesta de `POST /donaciones`.

### Implementación de la historia 5

- [X] T047 [US5] Agregar `RepositorioAvisos` a `src/rescate/donations_inventory/application/puertos.py`: agregar un aviso (data-model.md → `Aviso.loteId`, `Aviso.donanteId`, `Aviso.tipo`, `Aviso.fechaLimite`, `Aviso.tipoFecha`, `Aviso.disponible`, `Aviso.creadoEn`) y listarlos por donante o todos, por `creadoEn` descendente.
- [X] T048 [P] [US5] Implementar `RepositorioAvisos` en `src/rescate/donations_inventory/adapters/persistence/memoria.py`, con como máximo un aviso por `(loteId, tipo)` (FR-017).
- [X] T049 [P] [US5] Implementar `RepositorioAvisos` en `src/rescate/donations_inventory/adapters/persistence/sql.py` sobre `don.aviso` (`UNIQUE (lote_id, tipo)` ya existe en `001_don.sql`).
- [X] T050 [US5] En `src/rescate/donations_inventory/application/publicacion.py`, cuando `Lote.publicar` marque la alerta (data-model.md → `Lote.alertado`; research R8), insertar el aviso y registrar `AlertaVencimientoEmitida` con los campos de contracts/eventos.md en la misma unidad de trabajo, y devolver `alertaVencimiento = True` para ese lote. Hace pasar la parte de publicación de T045.
- [X] T051 [US5] Agregar `ServicioAvisos` a `src/rescate/donations_inventory/application/consultas.py` (donante: los suyos; administrador con `autorizar(actor, ADMINISTRAR)`: todos; otro perfil: `perfil_incompatible`). Hace pasar T045.
- [X] T052 [US5] Agregar `GET /avisos` (`consultarAvisos`) a `src/rescate/donations_inventory/adapters/api.py` según contracts/api.md. Hace pasar T046.
- [X] T053 [US5] Agregar `US5` a `HISTORIAS_IMPLEMENTADAS` en `tests/donations_inventory/test_trazabilidad.py` y ejecutar `uv run pytest tests/donations_inventory`.

---

## Fase 7: Historia 4 — CUM consulta las categorías admitidas (Prioridad: P3, incluida antes del punto de parada 2 porque RF-DON-11 es `MVP`)

**Objetivo**: el puerto `CatalogoCategorias` en `deps.extras["catalogo_categorias"]` (FR-013).
No usa base de datos ni depende de US3 ni de US5.

**Prueba independiente**: consultar las categorías y comprobar CAT-01..CAT-06 con nombre y sin
cadena de frío.

- [X] T054 [P] [US4] Escribir `tests/donations_inventory/test_categorias.py`: ESC-DON-52 a través de `deps.extras["catalogo_categorias"].listar()` tras `create_app`, sin unidad de trabajo ni base.
- [X] T055 [US4] En `src/rescate/donations_inventory/composicion.py`, hacer que `proveer(deps)` publique en `deps.extras["catalogo_categorias"]` un objeto con `listar()` sobre la constante de `src/rescate/donations_inventory/domain/categorias.py` (contracts/puertos.md; data-model.md → `Categoria.*`). Hace pasar T054.
- [ ] T056 [US4] **Coordinación con David (sin código en esta rama) — PR-2 a `shared/`** (research R7): David revisa un PR aparte que crea `src/rescate/shared/contratos/categorias.py` con `Categoria` y el `Protocol` `CatalogoCategorias`, y la fila en `docs/architecture/contratos-frontera.md`. Mientras tanto rige el sustituto de T055 (`deps.extras` sin tipo compartido). Al fusionarse, `src/rescate/donations_inventory/domain/categorias.py` usa el tipo de `shared`. David decide si CUM lo usa y si toma el `donanteId` de los eventos de inventario.
- [X] T057 [US4] Agregar `US4` a `HISTORIAS_IMPLEMENTADAS` en `tests/donations_inventory/test_trazabilidad.py` y ejecutar `uv run pytest tests/donations_inventory`.

---

## 🛑 PUNTO DE PARADA 2 — Catálogo, alertas al publicar y categorías

- [X] T058 Verificación de `AGENTS.md` §8 («Antes de un PR»), sin errores: `uv run ruff check src tests`, `uv run ruff format --check src tests`, `uv run pytest` y `python skills/hexagonal-guard/scripts/hexagonal_guard.py` con **0 violaciones** (avisos revisados a mano). Con `DATABASE_URL`, además `uv run pytest -m integracion tests/donations_inventory`.
- [X] T059 Recorrer `specs/002-donations-inventory/quickstart.md` §2, pasos 4 y 6, y anotar lo observado para la bitácora.

---

## Fase 8: Historia 6 — Revisión horaria: alerta al cruzar el umbral y recordatorio final (Prioridad: P3, omitible)

**Objetivo**: `RevisionAlertas` cada hora en el *lifespan* del router, con «una sola vez» por lote
y tipo (FR-016..FR-018, research R5). Depende de US5 (bandeja de avisos). Si se omite, `registrar`
no monta el *lifespan* y la alerta al publicar sigue igual.

**Prueba independiente**: ejecutar la revisión con una hora controlada sobre lotes sembrados y
contar avisos y eventos.

### Pruebas de la historia 6 (primero; deben fallar)

- [ ] T060 [P] [US6] Escribir `tests/donations_inventory/test_revision_alertas.py` (memoria, hora controlada): ESC-DON-24 (dos ejecuciones seguidas → 1 alerta), 25, 26 (recordatorio final una sola vez) y 40 (falla la ejecución de las 10:00 y la de las 11:00 avisa una vez, < 2 h después del cruce); sin avisos para lotes con 0 disponible o no elegibles (FR-018, SC-009); cruce simultáneo de los dos umbrales (primero la alerta y luego el recordatorio, cada uno una vez); un lote alertado que se agota y vuelve a `Publicado` no se alerta de nuevo; y una falla a mitad de ejecución que no repite los lotes ya avisados.
- [ ] T061 [P] [US6] Agregar a `tests/donations_inventory/test_integracion_postgres.py` (`@pytest.mark.integracion`) dos ejecuciones solapadas de la revisión en hilos con conexiones reales: cada lote recibe un solo aviso por tipo (`FOR UPDATE SKIP LOCKED` y `UNIQUE (lote_id, tipo)`).

### Implementación de la historia 6

- [ ] T062 [US6] Agregar a `RepositorioLotes` y `RepositorioAvisos` en `src/rescate/donations_inventory/application/puertos.py` la búsqueda de candidatos a `ahora` y el marcado condicional (data-model.md → `Lote.alertado`, `Lote.recordado`: solo si aún es falso, e informar si cambió).
- [ ] T063 [P] [US6] Implementar T062 en `src/rescate/donations_inventory/adapters/persistence/memoria.py`.
- [ ] T064 [P] [US6] Implementar T062 en `src/rescate/donations_inventory/adapters/persistence/sql.py` con `FOR UPDATE SKIP LOCKED`, el índice parcial de la revisión y `UPDATE … WHERE id = :id AND NOT alertado` (research R5).
- [ ] T065 [US6] Crear `src/rescate/donations_inventory/application/revision_alertas.py` con `RevisionAlertas.ejecutar(ahora)`: una unidad de trabajo por lote, aviso y `AlertaVencimientoEmitida` (`alertaVencimiento` o `recordatorioFinal`) en la misma transacción, logs `don_revision_alertas` y `don_revision_alertas_fallo` (research R9). Hace pasar T060 y T061.
- [ ] T066 [US6] Crear `src/rescate/donations_inventory/revision_alertas.py` con el `__main__` para ejecutar la revisión a mano (`uv run python -m rescate.donations_inventory.revision_alertas`; quickstart §4).
- [ ] T067 [US6] En `src/rescate/donations_inventory/composicion.py`, hacer que `registrar` asigne `router.lifespan_context` con la tarea horaria (al arrancar y cada 3600 s, `run_in_threadpool`, excepciones al log), con el mismo patrón que `src/rescate/reservations_logistics/composicion.py`. La tarea no arranca cuando `deps.configuracion.entorno == "pruebas"`, para que las pruebas HTTP no reciban avisos de la revisión (decisión de DON: RES sí la arranca en pruebas); `RevisionAlertas` se prueba llamando a `ejecutar(ahora)` directamente (T060).
- [ ] T068 [US6] Agregar `US6` a `HISTORIAS_IMPLEMENTADAS` en `tests/donations_inventory/test_trazabilidad.py` y ejecutar `uv run pytest tests/donations_inventory`.

---

## Fase 9: Cierre y evidencia

- [ ] T069 Verificación final de `AGENTS.md` §8 con lo que se haya construido: `uv run ruff check src tests`, `uv run ruff format --check src tests`, `uv run pytest`, `python skills/hexagonal-guard/scripts/hexagonal_guard.py` con 0 violaciones y, con `DATABASE_URL`, `uv run pytest -m integracion tests/donations_inventory`.
- [X] T070 [P] Comparar `docs/architecture/openapi/donations-inventory.json` con las rutas que quedaron en `src/rescate/donations_inventory/adapters/api.py` y completar «Resultado de la validación» en `specs/002-donations-inventory/quickstart.md` (sin inventar mediciones de NFR; las historias omitidas se dicen como pendientes).
- [X] T071 [P] Registrar en `skills/revision-humana.md`, con la plantilla del archivo, una entrada `RH-DON-NN` (siguiente libre: RH-DON-04) por cada error de la IA que el equipo detecte al implementar (API inventada, regla rota, prueba que no prueba nada), con herramienta, modelo y corrección.
- [X] T072 [P] Exportar la sesión de Claude Code de la implementación a `docs/ai-sessions/don/` (plan de E2, «Evidencia de autoría IA») y enlazarla desde la entrada de `/speckit-implement` en `docs/specs/donations-inventory/prompt-logbook.md`, como evidencia de «100 % IA».

---

## Fase 10: Escenarios BDD ejecutables con pytest-bdd (opción B, 7-dic)

**Propósito**: K2-03 pide «pruebas BDD de los escenarios MVP». Desde la PR #16 (IAM), `pytest-bdd` está en `pyproject.toml`, así que se ejecutan con él los `.feature` de E1 para un subconjunto representativo que cubre de RF-DON-01 a RF-DON-04. El resto del alcance sigue cubierto por las pruebas con docstring y `test_trazabilidad.py` (research R6), que **no se borran**. Decisión de Kelly del 7-dic (opción B).

**Escenarios:** ESC-DON-01 y 48 (RF-DON-01), ESC-DON-08 y 13 (RF-DON-02), ESC-DON-14 (RF-DON-03) y ESC-DON-18 (RF-DON-04).

- [X] T073 Crear `tests/donations_inventory/bdd/__init__.py` y `tests/donations_inventory/bdd/conftest.py` con el mismo patrón que `tests/identity_access/bdd/conftest.py`: ruta a `docs/specs/donations-inventory/scenarios.feature`, registro de las etiquetas como marcas y `pytest_bdd_apply_tag` para conservar las etiquetas originales. El `__init__.py` evita choques de nombre con el `conftest.py` de IAM.
- [X] T074 Crear `tests/donations_inventory/bdd/test_don_bdd.py` con un `@scenario` por cada escenario de la fase y los pasos de sus «Antecedentes» (hora «2026-12-01 10:00» en Colombia, donante en Funza, receptora verificada, CAT-01 a CAT-06). Los pasos llaman a la aplicación de DON (`ServicioPublicacion` y `ServicioInventario` sobre los repositorios en memoria, como `tests/donations_inventory/conftest.py`), nunca a SQL ni a otros contextos. Usar `parsers.parse` cuando el texto lleve datos, para no duplicar pasos.
- [X] T075 Comprobar que cada prueba BDD falla si se rompe la regla que verifica: cambiar a mano, sin hacer commit, una condición del dominio (p. ej. el orden de validación de `comprometer` o el motivo `fecha_limite_vencida`), ver la prueba en rojo y revertir. Anotar el resultado en la bitácora.
- [X] T076 Actualizar research R6 en `specs/002-donations-inventory/research.md` y la convención de pruebas al inicio de este archivo: BDD ejecutable para el subconjunto de la fase 10 y docstrings con trazabilidad para el resto del alcance.
- [X] T077 Verificación de `AGENTS.md` §8 (ruff check, ruff format --check, `uv run pytest` con y sin `DATABASE_URL`, `hexagonal_guard.py` con 0 violaciones) y entrada en la bitácora de DON.

---

## Dependencias y orden de ejecución

### Entre fases

- **Preparación (fase 1)**: sin dependencias.
- **Base (fase 2)**: depende de la fase 1; **bloquea** todas las historias.
- **US1 (fase 3)** y **US2 (fase 4)**: dependen solo de la base; pueden ir en paralelo. Tocan
  `composicion.py` las dos (T022 y T032): T022 primero.
- **Punto de parada 1**: requiere US1 y US2.
- **US3 (fase 5)**: depende de US2 (lotes publicados, router). **US5 (fase 6)**: depende de US2
  (publicación). US3 y US5 son independientes entre sí, salvo que editan los mismos archivos
  (`puertos.py`, `memoria.py`, `sql.py`, `consultas.py`, `api.py`), así que van una después de otra.
- **Punto de parada 2**: requiere US3, US5 y US4.
- **US4 (fase 7)**: depende solo de la base; puede hacerse en cualquier momento después de T022, pero
  debe estar antes del punto de parada 2 (RF-DON-11 es `MVP`).
- **US6 (fase 8)**: depende de US5.
- **Cierre (fase 9)**: después de la última historia que se haga.
- **Coordinación**: T023 (PR-1) puede abrirse en cuanto exista T008; T056 (PR-2), en cuanto exista
  T007. Ninguna bloquea a DON; T024 bloquea solo la fusión a `develop` (T036).

### Dentro de cada historia

Pruebas (deben fallar) → puertos → adaptadores de persistencia → servicios de aplicación → API →
composición → trazabilidad.

### Oportunidades de paralelismo

- Fase 1: T002 junto con T001.
- Fase 2: T003, T004 y T005 (pruebas, archivos distintos); luego T006, T007, T008, T009 y T011.
- US1: T016, T018, T019 y T020 (archivos distintos). T017 va después de T016 (mismo archivo).
- US2: T026 y T028. T027 va después de T026.
- US3: T037 y T038; luego T040 y T041.
- US5: T045 y T046; luego T048 y T049.
- US6: T060 y T061; luego T063 y T064.
- Cierre: T070, T071 y T072.

### Ejemplo en paralelo: historia 1

```text
Tarea: "T016 Pruebas de comprometer en tests/donations_inventory/test_inventario.py"
Tarea: "T018 Concurrencia de comprometer contra PostgreSQL en tests/donations_inventory/test_integracion_postgres.py"
Tarea: "T019 SC-005: flujos de RES con el adaptador real en tests/donations_inventory/test_res_con_inventario_real.py"
Tarea: "T020 Composición en tests/donations_inventory/test_composicion.py"
```

### Ejemplo en paralelo: historia 2

```text
Tarea: "T026 Publicación en tests/donations_inventory/test_publicacion.py"
Tarea: "T028 HTTP de publicación y mis lotes en tests/donations_inventory/test_api.py"
```

---

## Estrategia de implementación

### MVP primero (punto de parada 1)

1. Fases 1 y 2 (base).
2. US1: inventario real para RES.
3. US2: publicación y «mis lotes».
4. **Parar y validar** (T034–T036): es el MVP mínimo para la integración de la Fase 2 del plan del
   equipo (orden IAM → DON → RES → CUM).

### Entrega incremental

1. Punto de parada 1 → integración con RES en `develop`.
2. US3 + US5 + US4 → punto de parada 2.
3. US6 si alcanza el tiempo; si no, quedan pendientes en el quickstart y no se toca lo
   anterior.

### Notas

- [P] = otro archivo y sin dependencias pendientes.
- Verificar que cada prueba falla antes de implementar.
- Un commit por tarea o grupo lógico, en español y con prefijo `feat(don)`/`test(don)`, sin marcas de
  autoría de IA (AGENTS.md §5.7).
- Si al implementar una regla obliga a cambiar la spec de E1 o E2, se cambia en el mismo commit
  (AGENTS.md §1).
