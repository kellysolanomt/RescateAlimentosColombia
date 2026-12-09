# Tasks: IAM E2

Estado actualizado al cierre E2: cuenta/sesiones, expedientes y autorización conectados a DON/RES/CUM reales; recogida/recepción tras suspensión integradas en #20/#26. NFR, concurrencia de suspensión y exportación nativa IAM siguen pendientes. Cada ruta se refiere a la raíz del repositorio. Los avances fechados siguientes se conservan como historial, no como estado actual.

## Phase 1: Setup

- [x] T001 Verificar bibliotecas y parámetros de credenciales/sesión desde documentación primaria y completar specs/001-identity-access/research.md y docs/architecture/adr/ADR-006.md antes del código.
- [x] T002 Definir e implementar propuesta administrativa propia en administracion-inicial.md: bootstrap local único y representantes con identidad/representación revisadas por administrador ajeno. Autorizado por Yeiner para revisión de Kelly; ratificación compartida aún pendiente T020.
- [ ] T003 Acordar con DON/RES continuidad bajo suspensión y serialización en specs/001-identity-access/clarifications.md; no cambiar shared unilateralmente.
  Cierre parcial: continuidad acordada e integrada por #20/#26; prueba PostgreSQL reproducible en tests/identity_access/test_recorrido_postgres.py. La serialización con suspensión concurrente no está acreditada y mantiene esta tarea parcialmente abierta.
  Candidato separado para Jose: firma opcional receptora_id, fake con catálogo y matriz IAM implementados y probados; falta aprobación del contrato y llamada de recogida desde RES. La carrera con suspensión concurrente sigue fuera de lo acreditado.

## Phase 2: Foundational

- [x] T004 Definir puertos de repositorio, reloj, hash y sesión en src/rescate/identity_access/application/puertos.py; sin frameworks. Depende T001.
- [x] T005 Preparar migraciones en src/rescate/identity_access/adapters/persistence/migraciones/001_identidad.sql: usuarios.correo_normalizado UNIQUE, usuarios.administrador_global no autorregistrable; sesiones.usuario_id FK local y creada_en/expira_en/revocada_en UTC según data-model.md, tablas usuarios/sesiones. Depende T004.

## Phase 3: US1 - Registro y sesión

Prueba independiente: cuenta, inicio, límite exacto y cierre sin DON/RES/CUM.

- [x] T006 [US1] Crear pruebas primero en tests/identity_access/test_registro_sesiones.py: ESC-IAM-02/03/05 a 09; comprobar fallos antes de implementar.
- [x] T007 [US1] Implementar cuenta y sesión en src/rescate/identity_access/domain/identidad.py y application/identidad.py conforme a data-model.md: correo normalizado, usuario activo, rol no editable, expiración absoluta y revocación. Depende T004/T006.
- [x] T008 [US1] Implementar adaptadores de credenciales y persistencia en src/rescate/identity_access/adapters/security/ y adapters/persistence/; ningún secreto en logs/eventos/respuestas. Depende T001/T005/T007.
- [x] T009 [US1] Exponer registro/inicio/cierre en src/rescate/identity_access/adapters/api.py conforme a contracts/openapi.yaml, con cuerpo de error compartido y validación estricta de campos. Depende T008.
- [x] T010 [US1] Probar PostgreSQL real en tests/identity_access/test_integracion_sesiones.py: duplicado concurrente, hash persistido sin contraseña y revocación tras recargar repositorio. Depende T009.

## Phase 4: US2 - Organizaciones y decisiones

Prueba independiente: expediente sintético y administrador controlado, sin inventario.

- [x] T011 [US2] Completar contrato administrativo previo en contracts/organizaciones.openapi.yaml y exportación real en docs/architecture/openapi/identity-access.json. Alta operativa de membresías pendiente T002 y no expuesta.
- [x] T012 [US2] Preparar tests/identity_access/test_verificacion.py para ESC-IAM-01/04/16 a 19/27/28/31 a 35 y fallo de outbox ESC-IAM-22. Depende T011.
- [x] T013 [US2] Implementar domain/organizaciones.py y application/organizaciones.py: estados, identificación única, membresías locales, evidencias históricas, decisiones motivadas. Alta administrativa nueva con referencias/motivo y versión atómicos, sin reactivación ni gestión ampliada de membresías. Propuesta pendiente de revisión T020.
- [x] T014 [US2] Crear migración adapters/persistence/migraciones/002_organizaciones.sql y repositorios para tablas de T013; decisión, versión, estado y outbox atómicos. Probar concurrencia SQL. Depende T013.

## Phase 5: US3 - Habilitación vigente

Prueba independiente: PuertoAutorizacion sobre usuarios/membresías/organizaciones sintéticos, sin mutar inventario.

- [x] T015 [US3] Crear tests/identity_access/test_autorizacion.py: ESC-IAM-10 a 15/20/21/29; administrador global sin membresía ficticia. Fixtures controlados, sin resolver T002: 19 casos y un caso SQL de suspensión vigente.
- [x] T016 [US3] Implementar application/autorizacion.py conforme a shared/contratos/autorizacion.py; permisos secuenciales de recogida/recepción acordados en #20/#26. La garantía concurrente sigue pendiente en T003.
  Avance 2026-12-07: PUBLICAR/RESERVAR/ADMINISTRAR implementados; operaciones existentes NO_DISPONIBLE hasta T003. Tarea completa aún abierta.
  Avance candidato 2026-12-08: CONFIRMAR_RECEPCION admite representante activo Verificada/Suspendida; REGISTRAR_RECOGIDA exige receptora_id y estado Verificada, si falta conserva NO_DISPONIBLE. Propuesta de puerto/fake separada para revisión de Jose; falta integración RES.
- [x] T017 [US3] Conectar obtener_actor y autorizacion desde src/rescate/identity_access/composicion.py; modo real rechaza identidad X-Actor-*. DON/RES/CUM con IAM real y PostgreSQL probados en test_recorrido_postgres.py.
  Avance 2026-12-07: Actor Bearer + X-Organizacion-Id con representación vigente; conexión real en modo iam, producción rechaza fake. RES HTTP probado con inventario fake explícito, CUM con autorización real y auditoría de reserva; resolver probado con PostgreSQL. Pendiente DON real y recogida/recepción T003; tarea completa abierta. Contrato en contracts/autenticacion.md.

## Phase 6: Polish

- [x] T018 Crear skills/spec-to-tests con instrucciones, helper de sensibilidad y evidencia IAM. pytest-bdd explícito en dependencias/lock: 5 escenarios enlazados a fuente original, uno por RF MVP, de 41 declarados. No equivale a cobertura completa ni NFR medidos.
- [ ] T019 Ejecutar Ruff check/format, pytest y guard; actualizar bitácora y registrar errores reales detectados en skills/revision-humana.md. Medir NFR solo con método y entorno de E1.
  Cierre funcional ejecutado: 447 pruebas de base + nueva regresión SQL, Ruff y guard correctos; RTM 0 errores/16 avisos de consolidación. Aporte de limitaciones en docs/specs/identity-access/limitaciones-ia-e2.md. La medición NFR sigue pendiente, por eso no se marca toda la tarea completada.
- [ ] T020 Ejecutar quickstart.md con PostgreSQL y revisar el PR con Kelly, sin afirmar pruebas pendientes como aprobadas.

## Dependencies & Execution Order

T001 → T004/T005 → US1; T002 → US2; US2 más T003 → US3. El acuerdo de suspensión no bloquea la primera iteración de registro y sesiones. Pruebas T006 y documentación T011 pueden prepararse separadamente; no se delega trabajo en este incremento. Cada historia entrega un commit coherente con su evidencia y pruebas, seguido de integración.

## Implementation Strategy

Primero registro/sesiones, luego expedientes, después autorización integrada y Skill. Nunca activar una autorización real incompleta que conceda permisos por defecto. Los datos sintéticos no sustituyen el mecanismo operativo administrativo ni resuelven normas pendientes.
