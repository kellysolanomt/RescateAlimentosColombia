# Contratos de frontera entre contextos

Versión 1 · Fase 0 de la Entrega 2 · Código fuente de verdad: `src/rescate/shared/contratos/`.

Un contexto solo conoce a otro por estos contratos: un puerto síncrono dentro del proceso o un evento de dominio. Nunca importa el interior de otro contexto ni lee sus tablas (ADR-001, ADR-002). Cualquier cambio en un contrato (nombre, firma, campo obligatorio) va por PR a `shared/`, con revisión del dueño que lo implementa y de quien lo consume. Si se cambia en local, se rompen los *fakes* de los demás.

| Contrato | Implementa | Consume | Fuente en E1 | Código |
|---|---|---|---|---|
| Autorización | IAM | DON, RES, CUM | `identity-access/domain.md` §6–7 | `contratos/autorizacion.py` |
| `GestionInventario` | DON | RES | `donations-inventory/domain.md` §5, I-LOT-5/8/9 | `contratos/inventario.py` |
| Catálogo de eventos | Cada emisor | CUM (y RES para eventos de lote) | §4 DON, §2 RES, §7 IAM, §5 CUM | `contratos/eventos.py` |

## 1. Autorización (IAM)

- **Actor:** `usuario_id`, `organizacion_id`, `perfil` (`DONANTE`, `RECEPTORA`, `ADMINISTRADOR`). Lo entrega la dependencia `deps.obtener_actor`. IAM la provee; en modo *fake* se toma de las cabeceras `X-Actor-Usuario`, `X-Actor-Organizacion` y `X-Actor-Perfil`.
- **Administrador global sin organización seleccionada (IAM real):** se representa como `Actor(usuario_id, "", Perfil.ADMINISTRADOR)`. El valor vacío de `organizacion_id` no es un UUID ni implica una organización o membresía ficticia. DON, RES y CUM no deben convertirlo a UUID ni consultar una organización antes de comprobar el perfil requerido para la acción; el rol global no concede por sí solo permisos de donante o receptora ni titularidad sobre sus recursos. Un usuario no administrador que omite `X-Organizacion-Id` recibe 422 `organizacion_requerida`. Si selecciona una organización, IAM exige membresía activa y perfil correspondiente, también para un administrador global. Ver [ADR-006](./adr/ADR-006.md).
- **`autorizar(actor, accion, referencia) → DecisionAutorizacion`**, con acción `PUBLICAR`, `RESERVAR`, `REGISTRAR_RECOGIDA`, `CONFIRMAR_RECEPCION` o `ADMINISTRAR`.
- **Resultado:** `PERMITIDO`; `DENEGADO` con motivo `USUARIO_INACTIVO`, `SIN_MEMBRESIA`, `PERFIL_INCOMPATIBLE` u `ORGANIZACION_NO_VERIFICADA`; o `NO_DISPONIBLE`. `decision.exigir()` lanza `NoAutorizado` (403, con el motivo en minúsculas como código) o `NoDisponible` (503). Un estado desconocido nunca equivale a permiso (I-IAM-09).
- **Titularidad:** IAM decide si el actor puede actuar por su organización. Si es el titular de *ese* recurso (p. ej. el donante de la reserva), lo comprueba el contexto dueño del recurso.

### Ampliación propuesta IAM–RES (2026-12-08, revisión de Jose pendiente)

Firma compatible: `autorizar(actor, accion, referencia=None, *, receptora_id=None)`. El keyword se añade al protocolo, IAM y fake; las llamadas posicionales existentes siguen siendo válidas. En recogida, el actor es donante: RES debe pasar la receptora desde la reserva persistida, no del cliente ni cambiando el sentido de referencia. IAM exige donante verificado con representación activa y receptora Verificada; falta de receptora_id devuelve NO_DISPONIBLE, sin concesión por defecto.

CONFIRMAR_RECEPCION exige representante activo de la receptora y admite Verificada/Suspendida, sin habilitar nuevas reservas. RES debe comprobar titularidad y estado Recogida para que solo cierre una entrega existente. Estado/versión en la respuesta siguen describiendo la organización del actor, no la receptora adicional. No promete serialización con una suspensión concurrente ni consulta de tablas de RES desde IAM.

Fake con catálogo explícito aplica los mismos controles de estado; sin catálogo mantiene su modo local permisivo para compatibilidad de pruebas antiguas. Ese modo no acredita la política y no se usa en producción. Falta la llamada de recogida de RES y la prueba de flujo completo; este PR de contrato no modifica su contexto. Detalle y petición de revisión: specs/001-identity-access/propuesta-recogida-recepcion.md.

## 2. `GestionInventario` (DON → RES)

Las tres operaciones reciben la **unidad de trabajo de quien llama**, así que corren en la misma transacción PostgreSQL que la operación de RES. Si RES falla después, se revierte todo.

| Operación | Devuelve | Errores (código) |
|---|---|---|
| `comprometer(uow, lote_id, reserva_id, cantidad, clave_idempotencia)` | `Asignacion`: id, lote, reserva, donante, cantidad, unidad, ventana de recogida, plazo de aprovechamiento | `lote_no_encontrado` (404), `lote_no_elegible` (409), `inventario_insuficiente` (409, no se ajusta solo), `cantidad_invalida` (422) |
| `liberar(uow, asignacion_id)` | `ResultadoLiberacion` con `volvio_al_disponible` (falso si el lote ya no está vigente) | `asignacion_no_encontrada` (404), `asignacion_no_comprometida` (409) |
| `consumir(uow, asignacion_id, cantidad_entregada)` | `ResultadoConsumo` con entregada y faltante; el faltante **no** vuelve al disponible (I-LOT-9) | `lote_no_vigente` (409), `cantidad_invalida` (422), los de asignación |

Repetir `comprometer` con la misma clave y la misma reserva devuelve la asignación original. DON emite `InventarioComprometido`, `InventarioLiberado` e `InventarioConsumido` en la misma transacción.

## 3. Eventos de dominio

**Sobre común** (`EventoDominio.a_dict()`): `idEvento` (UUID), `tipo`, `versionEsquema`, `contexto` emisor, `agregadoId`, `actorId`, `ocurridoEnUTC`, `requestId` y `datos`. Los `Decimal` viajan como texto y las fechas en ISO 8601 UTC.

**Entrega:** el emisor llama a `uow.registrar_evento(evento)`. El evento queda en `shared.outbox` en la misma transacción que el cambio. El publicador lo entrega al menos una vez a los suscriptores del bus (`deps.bus.suscribir(tipo, manejador)`) y, si un manejador falla, lo reintenta con el mismo `idEvento`. **Los consumidores deduplican por `idEvento`.**

**Validación:** `registrar_evento` rechaza un tipo desconocido, un contexto emisor distinto, una versión distinta, la falta de campos obligatorios y los campos prohibidos (`codigo`, `codigoRecogida`, `contrasena`, `password`, `token`). Se permiten campos adicionales.

| Evento | Emite | Campos obligatorios en `datos` |
|---|---|---|
| `OrganizacionVerificada` | IAM | organizacionId, perfil, estadoAnterior, estadoNuevo, versionOrganizacion, decisionId, motivo |
| `OrganizacionSuspendida` | IAM | ídem |
| `OrganizacionRechazada` | IAM | ídem |
| `LotePublicado` | DON | loteId, donacionId, donanteId, categoria, unidad, cantidad, plazoAprovechamiento, fechaLimite |
| `LoteRetirado` | DON | loteId, donanteId, estadoNuevo |
| `LoteCerrado` | DON | loteId, donanteId, estadoNuevo |
| `LoteVencido` | DON | loteId, donanteId, estadoNuevo |
| `InventarioComprometido` | DON | loteId, asignacionId, reservaId, cantidad, unidad, disponibleRestante |
| `InventarioLiberado` | DON | loteId, asignacionId, reservaId, cantidad, unidad, volvioAlDisponible |
| `InventarioConsumido` | DON | loteId, asignacionId, reservaId, cantidadEntregada, cantidadFaltante, unidad |
| `AlertaVencimientoEmitida` | DON | loteId, donanteId, tipoAlerta |
| `ReservaCreada` | RES | reservaId, loteId, donanteId, receptoraId, cantidadReservada, unidad, venceEn |
| `ReservaCancelada` | RES | reservaId, loteId, donanteId, receptoraId, cantidadReservada, unidad |
| `ReservaExpirada` | RES | ídem |
| `RecogidaRegistrada` | RES | los de la reserva + cantidadEntregada, cantidadFaltante |
| `RecepcionConfirmada` | RES | los de la reserva + cantidadEntregada, cantidadRecibida, costoTransporte, avisoResponsabilidad, novedades |
| `SoporteDonacionEmitido` | CUM | soporteId, reservaId, consecutivo |
| `PrevalidacionCompletada` | CUM | prevalidacionId, loteId, resultado, modo |
| `PrevalidacionDegradada` | CUM | prevalidacionId, loteId, resultado, modo |

Quedan fuera de la versión 1, por ser `Posterior` en E1: `LoteModificado`, `PlazoExtendido`, `SoporteDonacionAnulado` y los cambios de membresía.

## 4. Cómo se conecta un contexto

Cada contexto crea `src/rescate/<contexto>/composicion.py`. `main.py` lo descubre y lo llama sin que haya que editarlo:

```python
def proveer(deps):            # opcional: reemplaza los fakes por el adaptador real
    deps.inventario = InventarioPostgres()          # DON, en la Fase 2

def registrar(app, deps):     # monta el router y suscribe manejadores
    app.include_router(crear_router(ServicioReservas(deps.unidad_de_trabajo, deps.inventario, ...)))
    deps.bus.suscribir("RecepcionConfirmada", manejador_cum)   # CUM
```

Dependencias disponibles en `deps`: `unidad_de_trabajo`, `autorizacion`, `obtener_actor`, `inventario`, `bus`, `reloj`, `configuracion` y `extras` (para puertos adicionales que acuerden dos contextos).

## 5. *Fakes* para trabajar en paralelo

`shared/fakes.py` implementa cada contrato en memoria con sus reglas reales: errores, idempotencia, reversión con la unidad de trabajo y concurrencia. Están probados en `tests/shared/test_fakes_contratos.py`. Por defecto (`AUTENTICACION=fake`) la aplicación usa `AutorizacionFake` e `InventarioFake`; en el entorno `local` hay un lote de prueba `lote-demo-1` con 40 unidades de pan. En la Fase 2, IAM y DON los reemplazan desde su `proveer`.

Pasar las pruebas contra los *fakes* no demuestra la integración. La prueba de punta a punta con PostgreSQL es la que cuenta.

## 6. Prevalidación (DON → CUM)

`[PENDIENTE: el puerto de entrada PrevalidadorDonaciones de CUM (Prevalidador en el dominio de DON, I-LOT-12) no tiene contrato en shared/contratos/. En E2 la prevalidación solo se expone por POST /prevalidaciones. Si DON la llama en proceso, se acuerda aquí la firma prevalidar(loteDeclarado) → Prevalidacion, con un fake que no bloquee la publicación (RN-09). Lo acuerdan Kelly y David.]`
