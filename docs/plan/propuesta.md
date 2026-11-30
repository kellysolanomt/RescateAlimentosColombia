# RescateAlimentos Colombia

**Propuesta de proyecto final — Fundamentos de Ingeniería de Software asistida por IA (ISIA), UNAL 2026-II**  
**Estado:** propuesta ajustada el 29-nov-2026 (ver `ajustes-2026-11-29.md`).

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
| Transportador | Gestionar recolección y entrega cuando sea necesario. **Fuera del MVP**: en el MVP la receptora recoge directamente. |
| Administrador | Verificar organizaciones, gestionar novedades y auditar operaciones. |

## 4. Ejemplo de funcionamiento

1. Una panadería de Funza publica 40 panes disponibles para donación, indicando condiciones de conservación, plazo de aprovechamiento y horario de recolección.
2. Una fundación reserva 30 unidades. El sistema actualiza el inventario disponible a 10 unidades mediante una transacción.
3. La fundación coordina la recogida directa (en el MVP no hay transportador).
4. El donante confirma la entrega a la fundación mediante un código único.
5. La fundación confirma la cantidad recibida y registra posibles novedades.
6. El sistema cierra la operación y conserva el historial de responsables, cantidades y fechas.

## 5. Alcance mínimo viable (MVP)

Flujo principal del MVP: **publicar lote → reservar (parcial, concurrente) → recogida directa con código → confirmar recepción con novedades → auditoría.**

- Autenticación, roles y verificación de organizaciones receptoras según la Ley 1990 art. 8 (ver `docs/research/normativa.md`).
- Publicación de donaciones por lote, categoría, cantidad y plazo.
- Catálogo con filtros por municipio, categoría y disponibilidad.
- Reservas parciales, control de concurrencia y liberación de reservas expiradas.
- Recogida directa por la receptora con código único.
- Confirmación de recepción y registro de novedades.
- Historial auditable de operaciones, soporte de cada entrega para el certificado de donación e indicadores simples (kg y lotes rescatados).
- Prevalidación de donaciones con IA (§6), con *fallback* manual.

Fuera del MVP: transportador y logística de terceros, pagos, venta de alimentos, GPS en tiempo real, optimización de rutas, aplicaciones móviles nativas, integraciones comerciales e indicadores avanzados. Frontend web mínimo, al final. Para reducir riesgos sanitarios, el piloto se limitaría a categorías de alimentos previamente definidas y excluiría inicialmente alimentos que requieran cadena de frío.

## 6. Participación de la inteligencia artificial

El enunciado exige que la solución integre GenAI, Server-Side Agents, RAG y MCP. Por eso habrá IA en tiempo de ejecución, además de su uso durante el desarrollo, en un único módulo de prevalidación de donaciones (contexto CUM): un agente LangGraph con RAG sobre pgvector, expuesto por MCP y con *fallback* a reglas deterministas.

| Tecnología | Aplicación propuesta |
|---|---|
| GenAI | Extraer datos de etiquetas o fichas de alimentos y autocompletar formularios. |
| Server-Side Agent | Coordinar el análisis documental desde el backend. |
| RAG | Recuperar referencias normativas y sanitarias pertinentes de un corpus oficial validado (`docs/research/normativa.md` y textos de las normas). |
| MCP | Exponer herramientas autorizadas de consulta de categorías, requisitos y datos del lote. |

El motor tradicional aplicará las reglas obligatorias. Los datos extraídos deberán confirmarse por una persona autorizada. La IA no certificará la inocuidad de los alimentos ni aprobará donaciones automáticamente. Si falla, se permitirá el registro manual sujeto a los mismos controles.

Durante el desarrollo también se utilizará IA para extraer reglas de negocio, modelar el dominio, elaborar especificaciones y mantener la trazabilidad, conforme al enunciado.

## 7. Reglas de negocio preliminares

- RN-01: solo organizaciones verificadas pueden publicar o reservar. Una organización receptora se verifica como ESAL legalmente constituida, con objeto social de distribución gratuita de alimentos y logística certificada por la autoridad competente (Ley 1990 art. 8 num. 2).
- RN-02: una reserva no puede superar el inventario disponible, incluso ante solicitudes concurrentes.
- RN-03: no se pueden publicar alimentos vencidos ni fuera de las categorías admitidas. Es una decisión de producto conservadora, no una prohibición legal expresa.
- RN-04: una reserva expirada libera inventario si el lote continúa siendo elegible.
- RN-05: la recolección y entrega deben respetar los plazos y condiciones definidos.
- RN-06: no se puede confirmar una recepción sin una recolección previa registrada.
- RN-07: las confirmaciones repetidas no deben duplicar movimientos de inventario.
- RN-08: toda modificación de cantidades y estados debe quedar auditada.
- RN-09: la indisponibilidad de la IA no debe bloquear el flujo manual autorizado.
- RN-10: se priorizan y alertan las donaciones publicadas con al menos 5 días antes del vencimiento (Ley 1990 art. 8 num. 2, "preferentemente").
- RN-11: cada entrega cerrada genera un soporte con donante, receptora, lote, cantidades, fechas y costos de transporte desagregados. Es el insumo del certificado de donación que emite la receptora (Ley 2380 art. 2).
- RN-12: la plataforma no certifica calidad ni inocuidad. La responsabilidad del recibo, el almacenamiento y la calidad es de la receptora (Ley 1990 art. 18), y así se muestra al confirmar la recepción.

Fuentes y análisis: `docs/research/normativa.md`.

## 8. Arquitectura propuesta

Monolito modular con arquitectura hexagonal (un paquete por Bounded Context, con sus puertos y adaptadores), API REST, base de datos relacional y módulo de IA desacoplado detrás de un puerto. Así cada contexto queda aislado, la IA puede reemplazarse por reglas sin tocar el dominio, y pgvector resuelve el RAG sin agregar otra base de datos.

| Componente | Decisión |
|---|---|
| Backend | Python 3.12 + FastAPI, gestionado con `uv` |
| Persistencia | PostgreSQL |
| Recuperación documental | pgvector (RAG del módulo CUM) |
| IA | LangGraph + Gemini, expuesto también por MCP; *fallback* a reglas |
| Pruebas y calidad | pytest (unitarias, integración, concurrencia), escenarios BDD, Ruff |
| Frontend | Web mínimo, al final (tecnología por definir en E3) |
| Operación | Docker Compose, CI/CD y observabilidad |
| Desarrollo | GitHub Spec Kit + OpenCode, ADRs y `AGENTS.md` |

Bounded Contexts: identidad y acceso (IAM); donaciones e inventario (DON); reservas y recogida (RES); cumplimiento y trazabilidad (CUM). Entidades principales: organización, usuario, donación, lote, reserva, recolección y entrega.

## 9. Alineación con la primera entrega

- Delimitar el problema colombiano y comparar soluciones existentes.
- Definir arquitectura, Bounded Contexts, lenguaje ubicuo, agregados, entidades y objetos de valor.
- Especificar requisitos funcionales y no funcionales cuantitativos (P95/P99, RPS, disponibilidad y tolerancia a fallos), con criterios Gherkin.
- Documentar técnicas, iteraciones y correcciones de prompts.
- Implementar dos Skills reutilizables: análisis de impacto de cambios DDD/BDD y auditoría de la matriz de trazabilidad (RTM).
- Preparar `/docs/specs`, archivos `.feature`, especificaciones, fuentes de diagramas, RTM y `prompt-logbook.md`.
- Entregar `grupo-X-e1.pdf` y repositorio con tag `v0.1.0` antes del 30 de noviembre de 2026 a las 23:59 COT.

## 10. Contexto colombiano y diferenciación

Se propone un piloto conceptual en Funza, Mosquera y Madrid (Cundinamarca).

La oferta de herramientas es escasa. Cheaf vende excedentes con descuento al consumidor, ABACO canaliza donaciones por contacto institucional con cada banco y la Ruta de Donación de Alimentos (Ley 2536 de 2025, art. 12) está ordenada pero no implementada. La alternativa más cercana, **EatCloud**, confirma que el problema es real y que hay demanda, pero su acceso gratuito se limita a 3 donaciones al mes y el resto de su oferta es de pago (actualizado el 30-nov; antes se describía como solo comercial).

El diferencial es la **combinación** del flujo, no una característica aislada: EatCloud también verifica que las receptoras sean ESAL. RescateAlimentos Colombia ofrece, con **libre acceso y sin tope** para donantes pequeños de un mismo municipio:

1. habilitación de receptoras con los tres criterios de la Ley 1990, art. 8, num. 2, incluida la logística certificada (RN-01);
2. reservas parciales de un lote sin sobreasignar el inventario, incluso con solicitudes simultáneas (RN-02);
3. trazabilidad de cantidades reservadas, entregadas, faltantes y recibidas por lote (RN-08);
4. un soporte por entrega con los costos de transporte desagregados, insumo del certificado de donación de la Ley 2380 de 2024 (RN-11).

Se afirma lo que el proyecto especifica, no lo que otras plataformas no hacen: sus portales autenticados no se probaron. Comparación y fuentes: `docs/research/originalidad.md`.

## 11. Decisiones

| Decisión | Estado |
|---|---|
| Problema y alcance | Alcance recortado al MVP de §5 (29-nov) |
| Diferenciador | Combinación de libre acceso sin tope + habilitación de receptoras según la Ley 1990 + reservas parciales concurrentes + trazabilidad por lote + soporte con transporte desagregado (§10; aprobado por el equipo el 30-nov) |
| Stack | Python + FastAPI, hexagonal, PostgreSQL + pgvector (§8) |
| IA en tiempo de ejecución | Sí, un solo módulo (§6), como exige el enunciado |

**Fuente académica:** enunciado oficial «Proyecto — Entregable 1 — Fundamentos de Ingeniería de Software asistida por IA», 2026-II, páginas 1–3. Las funcionalidades, arquitectura y reglas anteriores son propuestas del equipo por validar, no requisitos impuestos por el enunciado.
