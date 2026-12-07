# Plan de trabajo — Segunda entrega

RescateAlimentos Colombia · UNAL ISIA 2026-II

**Fecha oficial:** lunes 7 de diciembre de 2026, antes de las 23:59 COT. **Cierre interno propuesto:** 20:00 del mismo día.

**Grupo 2** → informe `grupo-2-e2.pdf` (máximo 20 páginas) y rama pública `entregable-2`.

## Objetivo
Convertir las specs de E1 en una arquitectura, un diseño detallado y un **prototipo funcional** que los respete. **Todo el código y la configuración se generan con IA** bajo revisión del equipo: nadie escribe código a mano. Cada integrante usa su propia herramienta de IA y la declara en su evidencia. Si algo generado está mal, se le pide a la IA que lo corrija y el error queda en el registro de revisión humana.

## Propuesta de arquitectura (a ratificar el sábado)
Parte de lo ya decidido (`propuesta.md` §8): monolito modular hexagonal, Python 3.12 + FastAPI, PostgreSQL, Docker Compose. Cada decisión se documenta como ADR en `docs/architecture/adr/` con alternativas y su relación con los NFR de E1.

| ADR | Decisión propuesta | NFR que justifica | Redacta |
|---|---|---|---|
| ADR-001 | Monolito modular hexagonal: un paquete por contexto (`domain`, `application`, `adapters`); ningún contexto importa el interior de otro. Se documenta con diagramas C4 en Mermaid: contexto, contenedores y componentes | NFR-RES-01, NFR-DON-01 (sin saltos de red dentro de la reserva) | Kelly |
| ADR-002 | Un PostgreSQL con un esquema por contexto; sin joins ni FKs entre esquemas | NFR-DON-02, NFR-RES-02, NFR-IAM-02 | Kelly |
| ADR-003 | Comunicación: puertos síncronos en proceso para lo transaccional (comprometer inventario dentro de la reserva) y eventos de dominio con *outbox* en PostgreSQL para lo demás (auditoría CUM, notificaciones) | NFR-RES-01, NFR-CUM-02 | Jose |
| ADR-004 | Modelo de IA: Gemini (Flash) detrás del puerto de salida `ExtractorEtiquetas` de CUM (el de entrada, que usa DON, es `PrevalidadorDonaciones`), con *timeout* y *fallback* a reglas; RAG con pgvector y MCP quedan para E3 | NFR-CUM-01, NFR-CUM-03, RN-09 | David |
| ADR-005 | Manejo de fallos: transacción atómica con bloqueo de fila e idempotencia por clave en reservas; 503 rápido ante caída de BD; reintentos del *outbox* | NFR-RES-02, NFR-DON-02 | Jose |
| ADR-006 | Seguridad y sesión: JWT corto + verificación de membresía/organización en cada petición | NFR-IAM-01 | Yeiner |
| ADR-007 | Observabilidad: logs JSON estructurados con `request_id` por petición, propagado a eventos y llamadas a la IA | Todos (trazar cada petición) | David |

El mínimo oficial son 5 decisiones (modelo de IA, base de datos, comunicación, manejo de fallos y una más); la tabla comparativa del informe se arma con las columnas de estas ADR. Reglas tradicionales: IAM, DON, RES y la auditoría de CUM. Agente de IA: solo la prevalidación de donaciones (complementaria, nunca bloquea; RN-09).

## Tareas individuales
| ID | Responsable | Actividad |
|---|---|---|
| Y2-01 | Yeiner | Contratos de IAM: OpenAPI de registro, autenticación, verificación de organización; revisar el puerto de autorización de la Fase 0 |
| Y2-02 | Yeiner | Modelo de datos IAM (esquema `iam`) y diagrama de secuencia *registro y verificación de organización* |
| Y2-03 | Yeiner | Implementar IAM con IA a partir de sus specs, con pruebas BDD de los escenarios MVP |
| Y2-04 | Yeiner | ADR-006 y Skill E2 `spec-to-tests` (ver abajo) con su evidencia |
| Y2-05 | Yeiner | Entradas de revisión humana (errores de la IA) y bitácora de IAM |
| K2-01 | Kelly | Contratos de DON: OpenAPI de publicación, catálogo y lotes; revisar el puerto atómico `comprometer` de la Fase 0 |
| K2-02 | Kelly | Modelo de datos DON (esquema `don`) y diagrama ER consolidado de los cuatro esquemas |
| K2-03 | Kelly | Implementar DON con IA, con pruebas BDD de los escenarios MVP |
| K2-04 | Kelly | ADR-001, ADR-002, diagrama C4 nivel 3 (componentes y conectores: los 4 contextos con sus puertos, adaptadores y conectores entre ellos) y Skill E2 `hexagonal-guard` con su evidencia |
| K2-05 | Kelly | Revisión humana y bitácora de DON |
| K2-06 | Kelly | Constitución en `.specify/memory/constitution.md` con `/speckit.constitution`, basada en ADR-001 y ADR-002 y alineada con `AGENTS.md` y `docs/architecture/contratos-frontera.md` |
| J2-01 | Jose | Contratos de RES; revisar el catálogo de eventos de la Fase 0; diagrama de secuencia *reserva parcial con compromiso de inventario* |
| J2-02 | Jose | Implementar RES con IA: reserva parcial atómica, idempotencia, cancelación, recogida con código; prueba de concurrencia |
| J2-03 | Jose | ADR-003, ADR-005 y Skill E2 `contract-checker` con su evidencia |
| J2-04 | Jose | **Liderar la integración (Fase 2)**: cambiar *fakes* por adaptadores reales en orden IAM → DON → RES → CUM y prueba de punta a punta |
| J2-05 | Jose | Ramas (`develop`, `entregable-2`), README de instalación desde cero, consolidar `skills/revision-humana.md`, bitácora de RES |
| D2-01 | David | **Fase 0, camino crítico (sábado):** esqueleto del repo generado con IA (paquetes por contexto, FastAPI, `docker-compose.yml`, `.env.example`, Ruff, pytest, migraciones por esquema) y diagramas C4 nivel 1 (contexto) y nivel 2 (contenedores) |
| D2-02 | David | **Fase 0:** núcleo `shared/`: logging con `request_id`, errores y 503, configuración, conexión a BD, unidad de trabajo (para `comprometer` dentro de la transacción de RES) y *outbox* |
| D2-03 | David | **Fase 0:** contratos de frontera y sus *fakes* en memoria: puerto de autorización (IAM), puerto atómico `comprometer` (DON) y catálogo de eventos con esquema (CUM); los revisan sus dueños |
| D2-04 | David | Contratos e implementación de CUM con IA: auditoría por eventos, expediente, adaptador Gemini con *timeout* + adaptador de reglas; diagrama de secuencia *publicación con prevalidación y fallback* |
| D2-05 | David | ADR-004, ADR-007, Skill E2 `ai-code-reviewer` con su evidencia; consolidar la evidencia de "100 % IA" y las limitaciones de la IA (aportes de todos) |
| D2-06 | David | Inicializar Spec Kit en `develop` (integraciones OpenCode y Claude Code, scripts `sh`) y documentar el flujo en `AGENTS.md` |

## Flujo SDD con Spec Kit
Cada contexto pasa por `/speckit.specify → clarify → plan → tasks → analyze → implement` y versiona el resultado en `specs/NNN-<contexto>/`: IAM `001`, DON `002`, RES `003`, CUM `004`. La constitución (K2-06) va primero, porque `plan` y `analyze` la verifican. `spec.md` referencia los RF, RN y escenarios de E1 sin copiarlos. Lo que se generó antes de tener spec se marca como especificación posterior al código. Las ADR siguen el formato MADR: estado, fecha, autores, contexto, al menos dos opciones con ventajas y desventajas, decisión y consecuencias.

## Skills nuevas (carpeta `/skills` en la raíz)
El enunciado pide al menos dos Skills **de arquitectura o programación**, distintas de las de E1 (que siguen en `.opencode/skills/`). Meta del equipo: cuatro, una por persona. Si falta tiempo, se priorizan `hexagonal-guard` y `contract-checker`, porque se validan con un script determinista.

| Skill | Responsable | Qué hace | Evidencia |
|---|---|---|---|
| `hexagonal-guard/` | Kelly | Revisa que el código generado respete ADR-001: el dominio no importa FastAPI, SQLAlchemy ni el SDK de IA; ningún contexto importa el interior de otro | Violaciones reales que cometió la IA y su corrección + defectos sembrados |
| `contract-checker/` | Jose | Compara endpoints y eventos implementados contra los contratos OpenAPI y el catálogo de eventos | Endpoints o campos inventados por la IA |
| `spec-to-tests/` | Yeiner | Convierte escenarios `.feature` en pruebas pytest-bdd conservando las etiquetas `@RF-…`, y avisa qué escenarios MVP quedan sin prueba | Pruebas que la IA dejó vacías o que pasaban sin verificar nada |
| `ai-code-reviewer/` | David | Lista de revisión para código generado: APIs o librerías inventadas, reglas de negocio rotas, errores tragados, falta de logs; alimenta el registro de revisión humana | Hallazgos reales en PRs del equipo |

Cada Skill lleva `SKILL.md`, script si aplica y `evidence/`. Cada integrante verifica que su herramienta de IA cargue la Skill desde `/skills` (o la enlaza donde su herramienta la busque) y lo anota en la evidencia.

## Registro de revisión humana y "100 % IA"
- `skills/revision-humana.md`, entradas `RH-<CTX>-NN`: qué se pidió a la IA, qué generó mal (error, invento, regla rota, prueba engañosa), cómo se detectó, cómo se corrigió (nuevo prompt) y commit.
- Evidencia de autoría IA: cada integrante usa su propia herramienta y declara herramienta y modelo en cada entrada `RH` y en su bitácora. Exporta las sesiones con el mecanismo de su herramienta a `docs/ai-sessions/<ctx>/` y las referencia desde la bitácora de su contexto. Ningún commit de código sin una sesión que lo respalde.
- Las limitaciones (pérdida de contexto, ruptura de reglas de diseño, errores de integración, pruebas engañosas) se anotan **mientras se trabaja**, con el ejemplo concreto.

## Alcance del prototipo (MVP funcional)
| Contexto | Debe funcionar el lunes |
|---|---|
| IAM | Registro, autenticación, verificación de organización receptora por el administrador |
| DON | Publicar donación con lotes, catálogo con filtros, compromiso atómico de inventario |
| RES | Reserva parcial, cancelación, expiración, recogida con código, idempotencia |
| CUM | Auditoría de eventos, prevalidación IA con *fallback* a reglas, expediente de la donación |

Flujo de punta a punta para la sustentación: receptora verificada → donante publica (prevalidación) → receptora reserva parte del lote → recogida con código → auditoría consultable. Los NFR siguen siendo **objetivos**: si se corre una prueba de carga, se reporta como medición de laboratorio con su entorno.

## Consolidación del informe (estructura oficial)
| Sección | Responsable | Páginas aprox. |
|---|---|---|
| 1. Equipo y roles (parte técnica que lideró cada uno) | Jose | 1 |
| 2. Resumen del sistema y prototipo, enlace a la rama `entregable-2` | Jose | 1 |
| 3. Arquitectura: organización de dominios, diagramas C4 (contexto, contenedores y componentes), 5+ ADR y tabla comparativa | Kelly (con ADR de todos) | 5 |
| 4. Diseño detallado: BD, contratos de API y eventos, 3+ diagramas de secuencia | Cada dueño su contexto; consolida Kelly | 5 |
| 5. Construcción con IA y revisión humana: evidencia 100 % IA, Skills nuevas, errores corregidos | David | 4 |
| 6. Limitaciones de la IA, hallazgos y lecciones | Yeiner (con aportes de todos) | 3 |

El enunciado dice "7 secciones exactas" pero enumera 6, y mezcla 20 y 25 páginas; el equipo lo toma como errores del documento: el informe lleva las 6 secciones enumeradas y máximo 20 páginas. Todos revisan el PDF; un integrante acordado hace el envío único.

## Repositorio
```text
rescate-alimentos/
├── src/rescate/
│   ├── shared/                  # logging, request_id, eventos, outbox, config
│   ├── identity_access/         # Yeiner   ┐
│   ├── donations_inventory/     # Kelly    │ cada uno: domain/ application/ adapters/
│   ├── reservations_logistics/  # Jose     │ (api, persistence, ai cuando aplique)
│   └── compliance_traceability/ # David    ┘
├── tests/                       # unit, bdd (desde .feature), integración, concurrencia
├── docs/architecture/           # adr/, diagramas .mmd, contratos (openapi/, events.md)
├── docs/specs/                  # specs de E1 (se actualizan si el diseño las cambia)
├── skills/                      # Skills E2 + revision-humana.md
├── .opencode/skills/            # Skills E1
├── docker-compose.yml
├── .env.example
└── README.md
```

## Trabajo en paralelo
Lo único que bloquea es lo que un contexto consume de otro; eso se resuelve primero (Fase 0, David) y después cada quien avanza contra *fakes* sin esperar a los demás.

| Fase | Cuándo | David | Yeiner, Kelly y Jose |
|---|---|---|---|
| 0 | Sáb. 5 dic., noche | D2-01 a D2-03 → merge a `develop` | Trabajo sin código: OpenAPI de su contexto, modelo de datos, ADR, diagrama de secuencia, diseño de su Skill; revisar los contratos de frontera |
| 1 | Dom. 6 dic. | CUM contra el *fake* de eventos | Cada uno implementa su contexto contra los *fakes*, con pruebas BDD, su Skill y el registro de revisión |
| 2 | Dom. 6 dic., noche | Apoya la integración | Jose lidera: PR pequeños a `develop`, *fakes* → adaptadores reales en orden IAM → DON → RES → CUM |
| 3 | Lun. 7 dic. | Prueba de punta a punta, `compose up` desde cero e informe | Lo mismo |

**Limitaciones que condicionan el orden:**
- **Todo con IA, incluido el esqueleto:** la Fase 0 tomará varias iteraciones; se arranca temprano y, si se demora, nadie queda bloqueado porque los demás tienen trabajo sin código.
- **Pérdida de contexto del agente:** sesiones cortas, una por contexto, con `AGENTS.md` y solo las specs de ese contexto; con los cuatro contextos a la vez el agente mezcla reglas.
- **Choques en archivos compartidos** (`pyproject`, `compose`, registro de routers, migraciones): solo David los toca en la Fase 0; después cada contexto registra su router y sus migraciones en su carpeta y su esquema, y `shared/` cambia solo por PR.
- **Contratos que cambian a mitad de camino:** un cambio en un puerto de frontera va por PR a `shared/`, no en local, porque rompe los *fakes* de los demás.
- **Pruebas engañosas contra *fakes*:** pasar la Fase 1 no garantiza la integración; por eso la Fase 2 va en orden y la prueba de punta a punta, el lunes temprano.
- **Clave, cuota y modelos de IA:** el *fallback* a reglas permite correr las pruebas de CUM sin clave de Gemini; cada integrante usa una herramienta de IA distinta, con sus propias cuotas y fallas (p. ej. modelos gratuitos que se cuelgan), así que conviene tener un modelo alterno.

## Cronograma
| Cuándo | Actividad |
|---|---|
| Sáb. 5 dic., tarde | Ratificar este plan y las ADR propuestas |
| Sáb. 5 dic., noche | Fase 0: esqueleto, `shared/`, contratos de frontera y *fakes* en `develop` (David); OpenAPI, modelo de datos, ADR y diagramas de cada contexto (todos) |
| Dom. 6 dic. | Fase 1: implementación por contexto con IA en `feature/*`, pruebas BDD, Skills y registro de revisión humana sobre la marcha |
| Dom. 6 dic., noche | Fase 2: PR a `develop` con revisión cruzada e integración en orden (lidera Jose) |
| Lun. 7 dic., hasta 14:00 | Fase 3: prueba de punta a punta, `docker compose up` desde cero en una máquina limpia, README |
| Lun. 7 dic., 14:00–20:00 | Informe `grupo-2-e2` y PDF (cierre interno 20:00) |
| Lun. 7 dic., antes de 23:59 | Rama `entregable-2` desde el commit validado de `develop`, tag `v0.2.0`, repo público verificado y envío único |

Revisiones: Yeiner → Kelly → Jose → David → Yeiner. Ramas (decidido por Jose el 5-dic): `develop` se crea desde `main` tras integrar el plan; cada contexto trabaja en su `feature/*` e integra por PR a `develop`; `entregable-2` se crea desde el commit de `develop` que pase la prueba de punta a punta; `develop` → `main` después, si el equipo lo acuerda.

## Checklist final
- [ ] Organización de módulos, fronteras, comunicación y qué usa reglas y qué usa IA.
- [ ] Diagramas de arquitectura desde el contexto general.
- [ ] 5+ ADR con tabla comparativa frente a los NFR de E1.
- [ ] Modelo de BD, contratos de API y eventos, 3+ diagramas de secuencia.
- [ ] Código por capas, manejo de errores y logs con `request_id`.
- [ ] 2+ Skills nuevas en `/skills` con evidencia y `revision-humana.md`.
- [ ] Evidencia de 100 % código generado con IA (sesiones exportadas).
- [ ] Limitaciones de la IA con ejemplos concretos.
- [ ] Pruebas automáticas que pasan; README para instalar, ejecutar y probar desde cero.
- [ ] `docker-compose.yml` y `.env.example` (sin secretos reales).
- [ ] Rama `entregable-2` en el repo público; PDF `grupo-2-e2.pdf` ≤ 20 páginas.

## Pendientes y supuestos
- Este plan es una propuesta: las ADR, las asignaciones, las cuatro Skills, el alcance del MVP y el cierre interno se ratifican en equipo.
- El plan general ubicaba el módulo de IA completo en E3; E2 pide separar las llamadas a la IA y decir qué funciona con agentes, por eso se adelanta un adaptador de IA mínimo con *fallback*. RAG, pgvector y MCP siguen en E3.
- Al cerrar, actualizar `AGENTS.md` (fase actual, estructura, ramas y tag) y `plan-general.md`.
- Fuente: PDF oficial «Entregable 2 - Fundamentos de Ingeniería de Software asistida por IA», 2026-II.
