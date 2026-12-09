# IAM E2 — validación por incrementos

## Estado de cierre funcional — 2026-12-08 COT

El texto posterior conserva resultados históricos por incremento; los bloqueos provisionales y cifras antiguas no describen el estado actual. #19 y #23 corrigieron seguridad, ADR y propagación de clave en Compose; #20/#26 integraron recogida y recepción con la receptora persistida.

- Integración de develop y #26: **447 pruebas aprobadas con PostgreSQL**, sin omisiones, en 67,96 s.
- Nueva regresión separada: **1 prueba aprobada en 9,29 s**, en tests/identity_access/test_recorrido_postgres.py, con BD temporal eliminada al terminar. Publica diez unidades, reserva dos más dos, recoge una, suspende receptora, bloquea otra recogida y nueva reserva, permite cerrar la recepción previa y comprueba saldo 6/2/2 y auditoría íntegra con recogida/recepción.
- Esta regresión usa IAM/DON/RES/CUM y persistencia reales; organizaciones y miembros verificados se preparan como fixtures IAM. No acredita el aprovisionamiento administrativo por HTTP ni una suspensión concurrente.
- Ruff check/formato correctos; guard 0 violaciones/4 avisos conocidos (dos SQL con constante de columnas CUM, descubrimiento dinámico de main y Connection bajo TYPE_CHECKING).
- RTM: 0 errores/16 avisos de consolidada desactualizada. Las fuentes por contexto son válidas; falta consolidación por su responsable.
- NFR-IAM-01/02, medición de disponibilidad, caída real de BD dentro de dos segundos, Gemini real y exportación nativa completa IAM siguen sin acreditarse.
- Arranque desde cero de Compose intentado con proyecto aislado rescate-cierre: bloqueado antes de construir por DNS de Docker Desktop (`auth.docker.io` no resuelve al descargar pgvector/pgvector:pg16). No se acredita Compose funcional desde cero ni se confunde este fallo de entorno con un fallo del producto.

Ver [limitaciones de IA para el informe](./limitaciones-ia-e2.md) y [PL-IAM-26](./prompts/PL-IAM-26.md).

## Historial: primer incremento de cuenta y sesiones

Fecha: 2026-12-06. Rama: feature/identity-access-e2. No es el cierre del MVP.

## Cambios

POST /iam/usuarios, POST /iam/sesiones y DELETE /iam/sesiones/actual. Credenciales con Argon2, token firmado, sesión revocable y reloj inyectado. Persistencia en esquema iam con unicidad de correo; doble de memoria transaccional para pruebas. Sin autoasignación de rol, membresía ni verificación de organización.

El modo fake mantiene los permisos simulados existentes. El modo iam conserva cerradas las operaciones representadas con 503 iam_autorizacion_pendiente hasta entregar autorización real; iniciar sesión no habilita por sí solo DON/RES. En producción, sin IAM_JWT_KEY o sin PostgreSQL la composición falla al iniciar. En local/pruebas sin clave se usa una efímera por instancia. La clave debe inyectarse como variable de entorno; no está incluida en Compose en este incremento y no se versiona.

## Verificaciones ejecutadas

Las pruebas se escribieron antes del módulo y fallaron por importación ausente. Luego se ejecutaron en Linux con Python 3.12.16, imagen python:3.12-alpine, uv.lock congelado y PostgreSQL 16 en contenedor privado sin publicar puertos.

- Suite completa: 81 passed, sin skips, con DATABASE_URL de la BD temporal.
- IAM: 13 casos, incluidos tres SQL: unicidad concurrente, revocación que sobrevive a nueva instancia y rollback de sesión.
- Ruff check y format: correctos.
- hexagonal-guard: 0 violaciones, 2 avisos existentes (descubrimiento dinámico de main y tipo Connection bajo TYPE_CHECKING); ambos corresponden a mecanismos documentados en la base.
- Auditor RTM: 36 requisitos, 129 escenarios declarados; 0 errores/0 avisos.
- openapi-spec-validator: contrato inicial válido. No confundir validación del documento con conformidad exhaustiva de endpoints.
- Diagnósticos del editor: sin errores en archivos propios.

Hay un aviso de deprecación existente en TestClient/Starlette sobre httpx. No se cambió el stack del equipo por ese aviso.

## Límites de evidencia

No son 37 escenarios IAM ejecutados ni pruebas pytest-bdd todavía. Los nombres de tests remiten a RF/ESC, pero la Skill de cobertura y etiquetas BDD sigue pendiente. Los NFR no se midieron; no hay evidencia de disponibilidad mensual. No se probaron pérdida/recuperación de BD ni todos los posibles fallos de credenciales.

En Windows, Control de aplicaciones bloqueó el lanzador pytest y extensiones nativas de SQLAlchemy. No se desactivó la política; se usó Docker. PyPI dentro del contenedor requirió las raíces públicas del sistema para TLS verificado. No se persistieron esas raíces ni secretos en el repositorio.

## Siguientes incrementos

Clarificaciones administrativas, organizaciones/evidencias/decisiones, autorización vigente y composición definitiva, OpenAPI administrativo, Skill spec-to-tests e integración con los módulos reales. No presentar el primer incremento como IAM listo para producción.

## Incremento posterior: núcleo de verificación

Se agregan 15 casos unitarios de dominio para RF-IAM-04/05: revisión por administrador activo ajeno, criterios de receptora, identidad/representación de donante, referencias de evidencias, rechazo/reenvío, suspensión, control de versión y decisión booleana explícita. Devuelve estado nuevo y decisión sin modificar el original. Todavía no escribe decisiones ni eventos en PostgreSQL; esa atomicidad requiere el siguiente incremento de aplicación y repositorios.

Resultado actual: 96 pruebas aprobadas en la rama IAM con PostgreSQL 16 (incluye las pruebas SQL previas de cuenta/sesión), Ruff/formato correctos, guard 0 violaciones/2 avisos conocidos, sin errores del editor. Las aclaraciones administrativas siguen pendientes y no se habilitaron nuevos endpoints de organizaciones.

Separadamente se revisaron #12/#13 en copia aislada: 128 pruebas aprobadas. Es otra composición de código; no se suman esos conteos ni se afirma integrar CUM en la rama IAM.

## Incremento de expedientes: aplicación, SQL y API

Solicitud sin membresía, consulta aislada, evidencias con revisor, corrección de nombre/contacto/municipio, decisión/reenvío/suspensión e historial local. El estado, la decisión y el evento se guardan en una UoW. Se verificó rollback por fallo inyectado en outbox y concurrencia: una confirmación y un conflicto, sin segundo evento.

Resultado: 110 pruebas aprobadas sin skips con PostgreSQL 16; IAM 42 casos, siete SQL. Ruff/formato correctos, tres OpenAPI válidos, guard 0 violaciones/2 avisos conocidos, RTM 0 errores/0 avisos; editor sin errores. La respuesta administrativa también se contrasta con su esquema. Persiste el aviso TestClient/httpx de la base.

Fixtures de administradores y miembros no constituyen aprovisionamiento operativo. No se habilitó autorización intercontextos: en modo iam sigue el 503 conservador; en fake se conserva el simulador. Faltan altas acordadas, autorización DON/RES, Skill/pytest-bdd y NFR medidos. El fallo real de evidencia propia se registra como RH-IAM-01, detección automática pendiente de revisión humana.
# Incremento de autorización — 2026-12-07

## Administración inicial y representantes — actualización posterior

Bootstrap local probado con bases PostgreSQL temporales: repetición, candidatos concurrentes, deshabilitado/ausente, administrador previo incluso deshabilitado, rollback/reintento; errores de consola sin URL ni traza. No se promovió ninguna cuenta real.

Alta de representantes: nueve casos en memoria, HTTP con sesión y campos estrictos, y SQL con fallo después de escribir membresía/auditoría, reversión total y reintento. Suite completa final: **151 passed**, sin omisiones, aviso existente TestClient/httpx. Ruff y formato correctos; OpenAPI administrativo y exportado válidos; guard 0 violaciones/2 avisos conocidos. RTM: 0 errores y **2 avisos** por RF-IAM-01 en consolidada pendiente; responsable debe integrar los nuevos ESC-IAM-38 a 41. No se editó la consolidada ajena.

Propuesta administrativa autorizada por Yeiner para revisión de Kelly. Integración Actor hacia DON/RES, suspensión de operaciones existentes, BDD ejecutable/Skill y mediciones NFR siguen pendientes. Para representación inicial preparar evidencias antes de verificar la organización; no se amplió la gestión de miembros ni se emitió evento nuevo a CUM.

Servicio PUBLICAR/RESERVAR/ADMINISTRAR sobre puertos actuales; proveedor Actor y activación HTTP intercontextos siguen pendientes. Pruebas nuevas: 19 casos en memoria y uno PostgreSQL (receptora aprobada, permiso, suspensión confirmada, denegación con versión nueva; no modifica outbox).

La primera ejecución SQL detectó una comparación incorrecta de roles, oculta por la fixture en memoria. Corregida y conservada como regresión. Suite completa en el contenedor Linux de validación con PostgreSQL 16: **130 passed**, sin omisiones, un aviso de deprecación existente de TestClient/httpx. Ruff check y format --check correctos; hexagonal-guard 0 violaciones/2 avisos conocidos de la base común.

NO_DISPONIBLE se prueba con fallo explícito inyectado, sin afirmar recuperación real de PostgreSQL en plazo. Sin mediciones NFR ni ejecución de todos los escenarios Gherkin. La evaluación no garantiza serialización con una operación futura. Recogida/recepción mantienen NO_DISPONIBLE en este servicio hasta acuerdo con RES. Composición real conserva su bloqueo previo.
