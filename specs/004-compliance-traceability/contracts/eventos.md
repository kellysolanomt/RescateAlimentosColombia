# Eventos — CUM, Entrega 2

Catálogo: `src/rescate/shared/contratos/eventos.py` (versión 1), documentado en `docs/architecture/contratos-frontera.md`. CUM no agrega ni cambia eventos del catálogo en E2.

## Consumidos (auditoría)

Llegan por el bus que alimenta el *outbox* (research R1), al menos una vez. Se deduplican por `idEvento` (R4).

| Emisor | Tipos | `referencias` | `participantes` |
|---|---|---|---|
| IAM | `OrganizacionVerificada`, `OrganizacionSuspendida`, `OrganizacionRechazada` | `organizacionId` | `organizacionId` |
| DON | `LotePublicado`, `LoteRetirado`, `LoteCerrado`, `LoteVencido`, `AlertaVencimientoEmitida` | `loteId`, `donacionId` | `donanteId` |
| DON | `InventarioComprometido`, `InventarioLiberado`, `InventarioConsumido` | `loteId`, `asignacionId`, `reservaId` | — (no traen organizaciones; se ven por el expediente del lote o de la reserva) |
| RES | `ReservaCreada`, `ReservaCancelada`, `ReservaExpirada`, `RecogidaRegistrada`, `RecepcionConfirmada` | `reservaId`, `loteId` | `donanteId`, `receptoraId` |

Además de las referencias de la tabla, siempre se agrega `agregadoId`. Los demás tipos del catálogo se ignoran sin error.

> Nota de acceso: los eventos de inventario no traen organizaciones, así que un participante no los ve en el expediente. Solo el administrador los ve. Se acepta en E2 y se anota para revisarlo con Kelly en la integración.

## Registro propio (no viaja por el bus)

| Tipo | Cuándo | Datos |
|---|---|---|
| `ConsultaHistorialDenegada` | Una consulta de expediente negada (FR-004) | `identificador`, `organizacionId` del actor, `perfil` |

## Emitidos

Se registran con `uow.registrar_evento` en la misma transacción que guarda la prevalidación (R9).

| Tipo | Cuándo | Campos obligatorios |
|---|---|---|
| `PrevalidacionCompletada` | estado `Completada` (modo `IA` o `Reglas` sin imagen) | `prevalidacionId`, `loteId`, `resultado`, `modo` |
| `PrevalidacionDegradada` | estado `Degradada` | `prevalidacionId`, `loteId`, `resultado`, `modo` |

`resultado` es el resumen de hallazgos por severidad (`{"IncumpleRegla": n, "Advertencia": n, "Informativo": n}`), nunca "aprobado" ni "rechazado". `SoporteDonacionEmitido` queda para E3.
