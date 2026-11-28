# RescateAlimentos Colombia

**Propuesta de proyecto final — Fundamentos de Ingeniería de Software asistida por IA (ISIA), UNAL 2026-II**  
**Estado:** propuesta para discusión del equipo.

## 1. Problema de negocio

Establecimientos como panaderías, supermercados y productores agrícolas pueden generar excedentes alimentarios aptos para el consumo que no serán comercializados. Al mismo tiempo, fundaciones, comedores comunitarios y bancos de alimentos necesitan abastecimiento. La coordinación de cantidades, horarios, conservación, transporte y recepción representa una oportunidad de mejora mediante software.

## 2. Solución propuesta

Construir una plataforma web de gestión logística que conecte donantes con organizaciones sociales verificadas, permitiendo publicar, reservar, recoger y entregar excedentes alimentarios de forma gratuita, con control de inventario y trazabilidad de cada operación.

El producto será principalmente software tradicional: la inteligencia artificial no será su interfaz principal ni una dependencia indispensable para las operaciones básicas.

## 3. Actores

| Actor | Responsabilidad |
|---|---|
| Donante | Registrar alimentos, cantidades, condiciones y horarios de entrega. |
| Organización receptora | Consultar disponibilidad, reservar y confirmar recepción. |
| Transportador | Gestionar recolección y entrega cuando sea necesario. |
| Administrador | Verificar organizaciones, gestionar novedades y auditar operaciones. |

## 4. Ejemplo de funcionamiento

1. Una panadería de Funza publica 40 panes disponibles para donación, indicando condiciones de conservación, plazo de aprovechamiento y horario de recolección.
2. Una fundación reserva 30 unidades. El sistema actualiza el inventario disponible a 10 unidades mediante una transacción.
3. La fundación coordina la recogida directamente o mediante un transportador registrado.
4. El donante confirma la entrega al transportador mediante un código único.
5. La fundación confirma la cantidad recibida y registra posibles novedades.
6. El sistema cierra la operación y conserva el historial de responsables, cantidades y fechas.

## 5. Alcance mínimo viable (MVP)

- Autenticación, roles y gestión de organizaciones verificadas.
- Publicación de donaciones por lote, categoría, cantidad y plazo.
- Catálogo con filtros por municipio, categoría y disponibilidad.
- Reservas parciales, control de concurrencia y liberación de reservas expiradas.
- Coordinación básica de recolección y entrega, incluyendo recogida directa.
- Confirmación mediante código único y registro de novedades.
- Historial de operaciones e indicadores de alimentos recuperados.
- Módulo inteligente complementario, sujeto a aclaración del docente.

Fuera del MVP: pagos, venta de alimentos, GPS en tiempo real, optimización avanzada de rutas, aplicaciones móviles nativas e integraciones comerciales. Para reducir riesgos sanitarios, el piloto se limitaría a categorías de alimentos previamente definidas y excluiría inicialmente alimentos que requieran cadena de frío.

## 6. Participación de la inteligencia artificial

El enunciado exige integrar GenAI, Server-Side Agents, RAG y MCP, pero no precisa si deben operar dentro del producto final o si pueden emplearse exclusivamente durante el SDLC. Se propone consultar al profesor.

Si se exige integración en tiempo de ejecución, se implementará un único módulo de prevalidación documental de donaciones:

| Tecnología | Aplicación propuesta |
|---|---|
| GenAI | Extraer datos de etiquetas o fichas de alimentos y autocompletar formularios. |
| Server-Side Agent | Coordinar el análisis documental desde el backend. |
| RAG | Recuperar referencias sanitarias pertinentes de un corpus oficial previamente validado. |
| MCP | Exponer herramientas autorizadas de consulta de categorías, requisitos y datos del lote. |

El motor tradicional aplicará las reglas obligatorias. Los datos extraídos deberán confirmarse por una persona autorizada. La IA no certificará la inocuidad de los alimentos ni aprobará donaciones automáticamente. Si falla, se permitirá el registro manual sujeto a los mismos controles.

Durante el desarrollo también se utilizará IA para extraer reglas de negocio, modelar el dominio, elaborar especificaciones y mantener la trazabilidad, conforme al enunciado.

## 7. Reglas de negocio preliminares

- RN-01: solo organizaciones verificadas pueden publicar o reservar.
- RN-02: una reserva no puede superar el inventario disponible, incluso ante solicitudes concurrentes.
- RN-03: no se pueden publicar alimentos vencidos ni fuera de las categorías admitidas.
- RN-04: una reserva expirada libera inventario si el lote continúa siendo elegible.
- RN-05: la recolección y entrega deben respetar los plazos y condiciones definidos.
- RN-06: no se puede confirmar una recepción sin una recolección previa registrada.
- RN-07: las confirmaciones repetidas no deben duplicar movimientos de inventario.
- RN-08: toda modificación de cantidades y estados debe quedar auditada.
- RN-09: la indisponibilidad de la IA no debe bloquear el flujo manual autorizado.

## 8. Arquitectura propuesta

Monolito modular con frontend web, API REST, base de datos relacional y módulo de IA desacoplado.

| Componente | Alternativa inicial |
|---|---|
| Frontend | React + TypeScript |
| Backend | FastAPI o Spring Boot, según experiencia del equipo |
| Persistencia | PostgreSQL |
| Recuperación documental | pgvector, si se requiere RAG en ejecución |
| Pruebas | Unitarias, integración, concurrencia y BDD |
| Operación | Docker Compose, CI/CD y observabilidad |

Contextos DDD candidatos: identidad y acceso; donaciones e inventario; reservas; logística; cumplimiento y trazabilidad. Entidades principales: organización, usuario, donación, lote, reserva, recolección y entrega.

## 9. Alineación con la primera entrega

- Delimitar el problema colombiano y comparar soluciones existentes.
- Definir arquitectura, Bounded Contexts, lenguaje ubicuo, agregados, entidades y objetos de valor.
- Especificar requisitos funcionales y no funcionales cuantitativos (P95/P99, RPS, disponibilidad y tolerancia a fallos), con criterios Gherkin.
- Documentar técnicas, iteraciones y correcciones de prompts.
- Implementar dos Skills reutilizables: análisis de impacto de cambios DDD/BDD y auditoría de la matriz de trazabilidad (RTM).
- Preparar `/docs/specs`, archivos `.feature`, especificaciones, fuentes de diagramas, RTM y `prompt-logbook.md`.
- Entregar `grupo-X-e1.pdf` y repositorio con tag `v0.1.0` antes del 30 de noviembre de 2026 a las 23:59 COT.

## 10. Contexto colombiano y diferenciación

Se propone un piloto conceptual en Funza, Mosquera y Madrid (Cundinamarca). El diferencial que se investigará es la combinación de donación gratuita entre organizaciones verificadas, reservas parciales, coordinación logística y trazabilidad de lotes, con controles contextualizados en Colombia.

**Pendiente crítico:** investigar plataformas de rescate alimentario y bancos de alimentos existentes, verificar si ofrecen funcionalidades equivalentes y validar el problema con potenciales usuarios. No se afirma todavía que la solución sea inédita. También se deberá verificar la normativa sanitaria y de donaciones aplicable antes de cerrar las reglas de negocio.

## 11. Decisiones para la reunión

1. ¿El equipo considera pertinente el problema y el alcance propuesto?
2. ¿Qué diferenciador podemos demostrar frente a soluciones existentes?
3. ¿Qué tecnologías domina el equipo?
4. ¿El profesor exige IA en tiempo de ejecución o basta con su uso durante el SDLC?

**Fuente académica:** enunciado oficial «Proyecto — Entregable 1 — Fundamentos de Ingeniería de Software asistida por IA», 2026-II, páginas 1–3. Las funcionalidades, arquitectura y reglas anteriores son propuestas del equipo por validar, no requisitos impuestos por el enunciado.
