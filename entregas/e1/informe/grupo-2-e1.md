# Grupo 02 — Entregable 1: RescateAlimentos Colombia

Fundamentos de Ingeniería de Software asistida por IA · Universidad Nacional de Colombia · 2026-II

> Fuente del informe. El PDF `grupo-2-e1.pdf` se compila desde este archivo. Cada sección resume y enlaza los artefactos del repositorio en el tag `v0.1.0`; la fuente de verdad son los archivos de `docs/specs/`. Responsables de consolidación: `docs/plan/plan-entrega-1.md`.

Repositorio: https://github.com/kellysolanomt/RescateAlimentosColombia/tree/v0.1.0

## 1. Equipo

`[PENDIENTE: Jose]` Identificador (Grupo 02) y nombres completos con correos institucionales de los cuatro integrantes.

## 2. Sistema de Software / Problema de Negocio

`[PENDIENTE: Jose]` Nombre de la solución, descripción breve del dominio, arquitectura propuesta (monolito modular hexagonal con cuatro Bounded Contexts, FastAPI, PostgreSQL + pgvector; `docs/plan/propuesta.md` §8) y URL del repositorio en el tag `v0.1.0`.

## 3. Delimitación del Problema y Análisis de Dominio (DDD)

`[PENDIENTE: Yeiner (contexto) y Kelly (DDD)]` Justificación contextual en Colombia, criticidad y riesgo, Bounded Contexts, lenguaje ubicuo, agregados y entidades.

Base aprobada por el equipo para la originalidad (30-nov):

> En Colombia se pierden o desperdician 9,76 millones de toneladas de alimentos al año (DNP, 2016), y la Ley 1990 de 2019 obliga a donar los excedentes aptos antes de destruirlos. Aun así, la oferta de herramientas es escasa. Cheaf vende excedentes con descuento al consumidor, ABACO canaliza donaciones por contacto institucional con cada banco, y la Ruta de Donación de Alimentos (Ley 2536 de 2025, art. 12) está ordenada pero no implementada. La alternativa más cercana, EatCloud, confirma la demanda, pero su acceso gratuito se limita a 3 donaciones al mes y el resto de su oferta es de pago. RescateAlimentos Colombia propone, con libre acceso y sin tope para donantes pequeños de un mismo municipio, la combinación de habilitación de receptoras con los tres criterios de la Ley 1990 (art. 8, num. 2), reservas parciales de un lote sin sobreasignar el inventario, trazabilidad de cantidades por lote y un soporte por entrega con los costos de transporte desagregados que exige el certificado de donación (Ley 2380 de 2024). Las fuentes públicas consultadas no documentan esa combinación en las alternativas, y no se probaron sus portales autenticados. Piloto: Funza, Mosquera y Madrid (Cundinamarca). Comparación y fuentes: `docs/research/originalidad.md`.

## 4. Especificación Formal de Requisitos (SDD y BDD)

`[PENDIENTE: Kelly, con aportes de todos]` Requisitos funcionales, NFR cuantitativos (P95/P99, RPS, disponibilidad y tolerancia a fallos) y escenarios Gherkin.

Cifras del repositorio integrado (30-nov), verificadas con `rtm-auditor`:

| Contexto | Responsable | Requisitos | Escenarios |
|---|---|---|---|
| Identidad y acceso (IAM) | Yeiner | 8 | 37 |
| Donaciones e inventario (DON) | Kelly | 11 | 43 |
| Reservas y logística (RES) | Jose | 7 | 18 |
| Cumplimiento y trazabilidad (CUM) | David | 10 | 31 |
| **Total** | | **36** | **129** |

## 5. Uso de Prompt Engineering y Modelos de Razonamiento

La IA se usó en las cuatro partes de la especificación: extraer reglas de negocio de la normativa, modelar el dominio, redactar requisitos y escenarios, y revisar la consistencia entre contextos. Cada integrante registró sus iteraciones en la bitácora de su contexto (24 entradas en total) con la técnica aplicada, el prompt inicial, la respuesta, lo que falló y cómo se refinó. Bitácora consolidada: `docs/specs/prompt-logbook.md`.

**Herramientas y modelos.** Claude Code con Claude Opus 5.5 (DON y CUM) y Codex con GPT-6 (IAM y RES). En dos iteraciones de CUM se usaron subagentes sin contexto previo, para que la respuesta dependiera solo del prompt evaluado.

### 5.1 Técnicas aplicadas

| Técnica | Uso | Resultado |
|---|---|---|
| Rol con restricciones | Todas las iteraciones: convenciones de `AGENTS.md`, decisiones cerradas y `[PENDIENTE]` para lo abierto | El modelo no cerró decisiones del equipo ni inventó reglas sin marcarlas |
| Fuentes cerradas y verificación en fuente primaria | Normativa (PL-CUM-01, PL-DON-01) y competidores (PL-IAM-04) | Se corrigieron dos afirmaciones falsas de resúmenes secundarios |
| Few-Shot | Escenarios de datos inválidos (PL-CUM-04) y formato de dominio y requisitos (PL-DON-02, 04) | Fijó el estilo y las etiquetas del equipo |
| Chain-of-Thought | Concurrencia del soporte, comparado con un prompt directo (PL-CUM-05) | 9 secuencias analizadas y 5 escenarios, frente a 1 del prompt directo |
| Extended Thinking | Estados del lote y carreras con reservas (PL-DON-03) | Detectó un invariante incompleto y separó los estados `Cerrado` y `Vencido` |
| Caso de regresión controlado | Validación de RN-01 (PL-RES-02) y defectos sembrados en la RTM | Demostró que una etiqueta sin aserción no acredita cobertura |

### 5.2 Resumen de iteraciones

1. **Normativa (PL-CUM-01).** El primer resumen afirmó que la Ley 2536 de 2025 permite donar alimentos vencidos. Al pedir citas textuales del normograma oficial, ninguna de las tres leyes lo regula. RN-03 («no publicar alimentos vencidos») se reclasificó como decisión de producto y no como mandato legal.
2. **Competidores (PL-CUM-02 y PL-IAM-04).** Una primera búsqueda concluyó, con base en prensa, que EatCloud era solo comercial. Otro integrante verificó la página oficial de precios y encontró un plan gratuito limitado a 3 donaciones al mes. El argumento de originalidad pasó de la gratuidad a la combinación del flujo (sección 3).
3. **Datos inválidos en el soporte (PL-CUM-04).** Con dos escenarios como ejemplo, el modelo copió bien el estilo, pero trató un evento ya ocurrido como un comando que se puede rechazar, repitió IDs existentes y omitió las reglas. El prompt refinado explicitó la semántica de evento y los invariantes: 6 escenarios válidos y un invariante nuevo (costo de transporte ≥ 0).
4. **Concurrencia (PL-CUM-05).** El prompt directo produjo un escenario e inventó un nombre de evento. Con razonamiento paso a paso (enumerar secuencias, decidir el estado correcto, agrupar), el modelo analizó 9 secuencias y propuso 5 escenarios, incluida la caída del consumidor y la numeración concurrente.
5. **Estados del lote (PL-DON-03).** El razonamiento extendido sobre casos borde mostró que la fórmula de disponibilidad no cuadraba y que «Vencido» mezclaba dos situaciones. También mostró que el modelo citó una fuente no autorizada, que se reemplazó.
6. **NFR (PL-DON-04).** El modelo propuso 50 RPS para el catálogo. La integrante preguntó cómo se validaría esa cifra; recalculada desde el tamaño del piloto (60 receptoras consultando cada 5 s ≈ 12 RPS), quedó en 15 RPS.
7. **Recogida parcial (PL-RES-03).** El borrador suponía que siempre se recoge lo reservado. Un ejemplo concreto del integrante (30 panes reservados, 10 disponibles) llevó a registrar el faltante declarado por el donante y a acordar con DON que no vuelve al catálogo.
8. **Revisión cruzada (PL-CUM-06, PL-IAM-02).** La revisión entre integrantes encontró defectos de significado que la auditoría automática no detecta: una regla de fechas que no distinguía tipos, un indicador que contaba soportes como lotes, y escenarios de rechazo faltantes en IAM.

### 5.3 Modelos de razonamiento

El razonamiento explícito rindió más en los casos borde: concurrencia, carreras entre expiración y recogida, y faltantes. Ahí los defectos están en las secuencias que nadie enumera, y pedir la enumeración antes del Gherkin cambió el resultado de forma medible (1 escenario contra 5). En tareas de formato, Few-Shot fue suficiente y más barato. En normativa, ninguna técnica de prompt sustituyó la lectura de la fuente primaria.

## 6. Configuración de Skills/Tools

El equipo implementó **cuatro Skills** (el mínimo es dos) en `.opencode/skills/`, en formato de Skills de OpenCode: un `SKILL.md` con frontmatter (`name`, `description`) e instrucciones paso a paso, y una carpeta `evidence/` con los casos aplicados (esperado frente a observado) y las correcciones. Forman una cadena para que la especificación evolucione ante un cambio sin reescribirse:

```text
cambio ──► domain-modeler ──► spec-writer ──► bdd-validator ──► rtm-auditor
           (impacto DDD)      (RF/NFR y       (regresiones      (consistencia
                               escenarios)     en Gherkin)       de la RTM)
```

| Skill | Responsable | Qué hace | Cómo se validó |
|---|---|---|---|
| `domain-modeler` | Yeiner | Recibe un cambio y entrega el delta del modelo DDD con su impacto en requisitos, escenarios y filas de la RTM, conservando IDs | Caso común del equipo: precisión de RN-01 (receptoras ESAL con logística certificada) |
| `spec-writer` | Kelly | Propaga el impacto a `requirements.md` y `.feature` con la mínima edición; los IDs nuevos son siempre los siguientes nunca usados | Tres casos sobre DON (faltante en recogida parcial, lote elegible frente a vigente), con la salida esperada escrita antes de ejecutar |
| `bdd-validator` | Jose | Compara el Gherkin antes y después del cambio: etiquetas huérfanas, requisitos sin escenario y cobertura de reglas perdida | Variante controlada que eliminaba el caso negativo de RN-01 |
| `rtm-auditor` | David | Ejecuta `scripts/audit_rtm.py`, un script determinista que contrasta requisitos, escenarios y RTM, y propone la actualización | Auditoría del borrador real de CUM y 5 defectos sembrados a propósito |

**Decisión de diseño.** Las comprobaciones mecánicas (IDs, etiquetas, filas de la RTM) las hace un script, no el modelo: la Skill prohíbe reproducirlas a mano o inventar un reporte. Las Skills de significado (`domain-modeler`, `spec-writer`, `bdd-validator`) exigen releer cada cambio contra el modelo de dominio.

Resultado sobre el repositorio integrado (30-nov): `audit_rtm.py` da 0 errores en 36 requisitos y 129 escenarios, y el parser `gherkin-official` acepta los cuatro archivos `.feature`.

### 6.1 Correcciones de alucinaciones, ambigüedades y regresiones

| Skill | Problema detectado | Tipo | Corrección |
|---|---|---|---|
| `spec-writer` | Escribió escenarios para consumir inventario en lotes `Cerrado` y `Vencido`, que no pueden ocurrir; el auditor dio 0 errores igual | Alucinación por analogía | Nuevo paso: comprobar que cada comportamiento sea alcanzable en la máquina de estados |
| `spec-writer` | Trataba el «0 errores» del script como prueba suficiente | Exceso de confianza en la verificación automática | El paso final exige releer cada escenario nuevo después del script |
| `spec-writer` | Escribió «al consumir, el lote siempre está elegible», pero un lote `Agotado` no es elegible (detectado por Jose en la revisión) | Incoherencia con el lenguaje ubicuo | Se separaron los términos «elegible» y «vigente» y la Skill verifica los términos usados |
| `bdd-validator` | Una revisión basada en etiquetas daba por cubierta RN-01 aunque se había eliminado el caso de rechazo | Regresión silenciosa | Exige una aserción de rechazo con inventario intacto, no solo la etiqueta |
| `rtm-auditor` | Un ID de escenario duplicado produjo errores en cascada sobre filas correctas | Ruido que puede inducir una regresión | Orden obligatorio de corrección por causa raíz y nueva ejecución del script |
| `rtm-auditor` | En el borrador de CUM, dos requisitos declaraban reglas que ningún escenario verificaba | Defecto real de especificación | Escenario corregido (fecha a 2 días) y etiqueta agregada |
| `domain-modeler` | RF-IAM-04 exigía tres criterios, pero solo un escenario comprobaba la falta de uno | Cobertura negativa incompleta | ESC-IAM-31 y 32 agregados sin crear un requisito duplicado |

**Límite reconocido.** La auditoría estructural es necesaria pero no suficiente: en tres contextos el script dio 0 errores mientras había defectos de significado, que se encontraron releyendo contra el dominio y en la revisión cruzada. El caso común de RN-01 pasó por `domain-modeler` y `bdd-validator`. Recorrer la cadena completa de las cuatro Skills con un mismo cambio queda para la E2.

## 7. Hallazgos y Lecciones Aprendidas (Findings)

`[PENDIENTE: Yeiner, con aportes de todos]` Defectos encontrados (esperado frente a observado), ambigüedades en prompts y especificaciones, y componentes difíciles de definir. Insumos: la sección 5.2, la tabla 6.1 y los «hallazgos transversales» de `docs/specs/prompt-logbook.md` §5.
