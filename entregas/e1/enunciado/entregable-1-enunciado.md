# Proyecto — Entregable 1: Fundamentos de Ingeniería de Software asistida por IA

Universidad Nacional de Colombia · Unidades 1 y 2 · 2026-II

> Transcripción del PDF oficial `entregable-1-enunciado.pdf` (misma carpeta). Ante cualquier diferencia, prevalece el PDF.

El proyecto del curso consiste en el diseño, construcción, prueba, operación y sustentación de una solución de software original, orientada a resolver un problema real de negocio contextualizado en Colombia que no cuente con una solución pública ampliamente disponible en Internet. La solución debe desarrollarse aplicando rigurosamente el Ciclo de Vida del Desarrollo de Software (SDLC) end-to-end, integrando técnicas avanzadas de Inteligencia Artificial Generativa (GenAI), Server-Side Agents, Retrieval-Augmented Generation (RAG) y Model Context Protocol (MCP).

## 1. Objetivo

El objetivo de la Entrega 1 es establecer la base analítica, conceptual y de especificación formal del proyecto de software, alineado con los Módulos 1 (Prompt Engineering) y 2 (Requisitos y Spec-Driven Development) del syllabus. El equipo debe delimitar rigurosamente un problema real de negocio contextualizado en Colombia, demostrando la inexistencia de una solución pública o comercial equivalente, y especificar formalmente sus requerimientos y modelo de dominio mediante DDD, SDD y BDD, soportado en evidencias estructuradas de GenAI.

## 2. Requerimientos Técnicos

### a. Delimitación del Problema y Análisis de Dominio (DDD)

Caracterización del problema real de negocio en el contexto colombiano demostrando la inexistencia de soluciones públicas de libre acceso equivalentes. Incluye la justificación de criticidad/riesgo y el modelado formal del dominio utilizando Domain-Driven Design (DDD): delimitación explícita de Bounded Contexts, construcción del Lenguaje Ubicuo, definición de Agregados, Entidades y Objetos de Valor (Value Objects).

### b. Especificación Formal de Requisitos (SDD y BDD)

Especificación formal de Requisitos Funcionales y Requisitos No Funcionales (NFRs) estructurada bajo el enfoque Spec-Driven Development (SDD). Los NFRs deben ser obligatoriamente cuantitativos con métricas explícitas de latencia (percentiles P95/P99 en ms), throughput (RPS), disponibilidad (%) y tolerancia a fallos. Cada requerimiento debe incluir sus criterios de aceptación verificables expresados en formato formal Gherkin/BDD (Given-When-Then).

### c. Uso de Prompt Engineering y Modelos de Razonamiento

Documentar en una bitácora cómo se usó la IA para extraer reglas de negocio, definir el dominio (DDD) y escribir las especificaciones (SDD/BDD). No basta con pegar un prompt suelto; cada entrada debe incluir:

- **Técnica aplicada:** qué estrategia se usó y por qué (ej. asignar un rol con restricciones, dar ejemplos de entrada/salida (*Few-Shot*), pedir razonamiento paso a paso (*Chain-of-Thought*) o usar modos de razonamiento profundo (*Extended Thinking*) para resolver casos borde complejos).
- **Iteración:** el prompt inicial, la respuesta obtenida, qué falló o quedó ambiguo y cómo se refinó el prompt hasta lograr un resultado válido.

### d. Configuración de Skills/Tools

Diseño, implementación y documentación de **al menos dos (2) Skills reutilizables** (archivos de instrucciones estructuradas / flujos de asistente) diseñadas para que la definición del proyecto pueda **evolucionar de forma incremental** ante cambios de alcance o nuevas reglas de negocio sin tener que reescribir o redefinir todo desde cero (por ejemplo: una *Skill* para analizar el impacto de cambios en el modelo de dominio DDD y propagarlos a los escenarios BDD, y otra *Skill* para auditar consistencia y actualizar automáticamente la Matriz de Trazabilidad RTM). Debe adjuntarse en el repositorio el código/definición de las Skills creadas que evidencie cómo el equipo validó sus salidas y corrigió alucinaciones, ambigüedades o regresiones en las especificaciones.

## 3. Entrega

### Artefacto

El entregable principal consiste en un informe técnico PDF único (`grupo-X-e1.pdf`) con la siguiente estructura numerada exacta:

1. **Equipo:** identificador del grupo (Grupo 01, Grupo 02, ...) y nombres completos con correos institucionales de los integrantes.
2. **Sistema de Software / Problema de Negocio:** nombre de la solución, descripción breve del dominio, arquitectura propuesta y URL del repositorio Git en el tag/release `v0.1.0`.
3. **Delimitación del Problema y Análisis de Dominio (DDD):** justificación contextual en Colombia, Bounded Contexts, Lenguaje Ubicuo, Agregados y Entidades.
4. **Especificación Formal de Requisitos (SDD y BDD):** requerimientos funcionales, NFRs cuantitativos (P95/P99) y escenarios Gherkin.
5. **Uso de Prompt Engineering y Modelos de Razonamiento:** técnicas aplicadas y resumen de iteraciones.
6. **Configuración de Skills/Tools:** configuración de asistentes e informe de correcciones de alucinaciones.
7. **Hallazgos y Lecciones Aprendidas (Findings):** defectos encontrados (esperado vs. observado), ambigüedades en prompts/especificaciones y componentes difíciles de definir con su respectiva justificación.

**Artefactos Complementarios en Repositorio Git:** carpeta `/docs/specs` conteniendo archivos `.feature` (Gherkin), especificaciones SDD en Markdown/YAML, fuentes de diagramas BPMN/Mermaid, RTM en CSV/Markdown y `prompt-logbook.md` con configuraciones de Skills/Tools.

### 4.2. Formato de Entrega

Entrega única por equipo a través de Google Classroom (o plataforma oficial del curso). Se debe subir el documento PDF compilado nombrando el archivo exactamente `grupo-X-e1.pdf` (donde X es el número de grupo asignado), adjuntando en el texto de la entrega la URL del repositorio Git oficial con el tag `v0.1.0`. Nota: solo un integrante del equipo debe realizar el envío.

### 4.3. Fecha Límite de Entrega

Lunes, 30 de noviembre de 2026, antes de las 23:59 (COT).
