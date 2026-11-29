# AGENTS.md — RescateAlimentos Colombia

Manual operativo para asistentes de IA que trabajen en este repositorio. Léelo completo antes de modificar cualquier archivo.

## 1. Qué es este proyecto

Proyecto final de *Fundamentos de Ingeniería de Software asistida por IA* (UNAL, 2026-II). Plataforma web gratuita que conecta **donantes** de excedentes alimentarios (panaderías, supermercados, productores) con **organizaciones receptoras verificadas** (fundaciones, comedores, bancos de alimentos): publicar, reservar (incluso parcialmente), recoger, entregar y confirmar, con inventario y trazabilidad de cada operación. Piloto conceptual: Funza, Mosquera y Madrid (Cundinamarca).

- Contexto y alcance: `docs/plan/propuesta.md`
- Plan general y por entrega: `docs/plan/plan-general.md`, `docs/plan/plan-entrega-1.md`
- Responsables: `docs/plan/responsabilidades.md`
- Enunciado vigente: `entregas/e1/enunciado/entregable-1-enunciado.md` (prevalece el PDF de la misma carpeta)

**Fase actual: Entrega 1 (especificación).** No hay código de aplicación todavía. El trabajo es DDD, SDD, BDD, RTM, bitácora de prompts y Skills. No generes código de producto salvo que se pida explícitamente.

## 2. Estructura del repositorio

```text
AGENTS.md                      # este archivo
README.md
entregas/e1/
  enunciado/                   # PDF oficial + transcripción .md
  informe/                     # grupo-2-e1.md (fuente) y grupo-2-e1.pdf (compilado)
docs/
  plan/                        # propuesta, planes y responsabilidades
  research/                    # problema en Colombia, competidores, normativa (con fuentes)
  architecture/                # arquitectura, ADRs, contratos entre contextos
  specs/
    identity-access/           # IAM — Yeiner
    donations-inventory/       # DON — Kelly
    reservations-logistics/    # RES — Jose
    compliance-traceability/   # CUM — David
    rtm.csv                    # RTM consolidada
    prompt-logbook.md          # bitácora consolidada + configuración de Skills
.opencode/skills/              # domain-modeler, spec-writer, bdd-validator, rtm-auditor
```

Cada carpeta de contexto contiene `domain.md`, `requirements.md`, `scenarios.feature`, diagramas `*.mmd`, `traceability.csv` y `prompt-logbook.md` (ver el README de cada carpeta).

**Propiedad:** cada integrante es dueño de su carpeta de contexto. No edites la carpeta de otro contexto sin que su dueño lo pida; si un cambio te obliga a tocarla, propónlo como nota o PR aparte. Los archivos consolidados (`rtm.csv`, `prompt-logbook.md`, informe) se editan solo por quien los consolida según `docs/plan/plan-entrega-1.md`.

## 3. Lenguaje ubicuo base

Usa estos términos con este significado exacto, en español, en specs, Gherkin y diagramas. Si necesitas un término nuevo, agrégalo al `domain.md` de su contexto antes de usarlo.

| Término | Significado |
|---|---|
| Donante | Establecimiento que publica excedentes aptos para consumo. |
| Organización receptora | Fundación, comedor o banco de alimentos verificado que reserva y recibe. |
| Transportador | Actor registrado que recoge y entrega cuando la receptora no recoge directamente. **Fuera del MVP**: no se especifica en E1 salvo como requisito `Posterior`. |
| Administrador | Verifica organizaciones, gestiona novedades y audita. |
| Donación | Publicación de un donante; agrupa uno o más lotes. |
| Lote | Cantidad homogénea de un alimento con categoría, unidad, plazo de aprovechamiento y condiciones de conservación. |
| Reserva | Compromiso de una receptora sobre una cantidad de un lote; puede ser parcial y expira. |
| Recolección / Entrega | Paso del lote del donante al transportador o receptora / de este a la receptora, confirmados con código único. |
| Novedad | Diferencia o incidente registrado (faltante, daño, retraso). |

## 4. Convenciones de especificación

**Identificadores** (códigos de contexto: `IAM`, `DON`, `RES`, `CUM`):

| Artefacto | Formato | Ejemplo |
|---|---|---|
| Requisito funcional | `RF-<CTX>-NN` | `RF-RES-03` |
| Requisito no funcional | `NFR-<CTX>-NN` | `NFR-RES-01` |
| Regla de negocio | `RN-NN` (globales, numeración de `propuesta.md`) | `RN-02` |
| Entrada de bitácora | `PL-<CTX>-NN` | `PL-CUM-02` |
| Decisión de arquitectura | `ADR-NNN` | `ADR-001` |

**Requisitos (SDD):** cada RF/NFR tiene enunciado, justificación, reglas de negocio relacionadas, prioridad (`MVP` o `Posterior`) y criterios de aceptación que remiten a escenarios Gherkin concretos. Nada de "rápido", "seguro" o "escalable" sin número.

**NFRs:** siempre cuantitativos: latencia P95 y P99 en ms, throughput en RPS, disponibilidad en %, tolerancia a fallos (qué falla, qué se degrada, en cuánto se recupera). Indica carga, entorno y método de medición. Son **objetivos**, nunca resultados medidos: no inventes mediciones.

**Gherkin:** archivos `.feature` en español (`# language: es`, `Característica`, `Escenario`, `Dado`, `Cuando`, `Entonces`). Cada escenario lleva la etiqueta de su requisito (`@RF-DON-02`) y, si aplica, de su regla (`@RN-02`). Datos concretos y verificables (cantidades, fechas, estados), un comportamiento por escenario, e incluye casos negativos y de borde (concurrencia, expiración, confirmación duplicada).

**RTM:** columnas fijas de `docs/specs/rtm.csv`. Todo RF/NFR aparece en la RTM con al menos un escenario; todo escenario apunta a un requisito existente. No dejes IDs huérfanos.

**Diagramas:** fuentes Mermaid (`.mmd`) versionadas; nada de imágenes sin fuente.

## 5. Reglas para asistentes de IA

1. **No inventes hechos.** Cifras, normas (leyes, resoluciones INVIMA, decretos) y competidores deben llevar fuente verificable con URL y fecha de consulta en `docs/research/`. Si no pudiste verificarlo, márcalo como `[POR VERIFICAR]`.
2. **"No se encontró equivalente" no es lo mismo que "no existe".** La originalidad se argumenta con la comparación documentada de alternativas, no por afirmación.
3. **No cierres decisiones abiertas del equipo.** Las ya cerradas están en `docs/plan/ajustes-2026-11-29.md` (stack, IA en ejecución, grupo 2, MVP). Si las necesitas, deja `[PENDIENTE: …]` y avisa.
4. **Cambios incrementales:** al modificar el dominio o una regla, identifica qué requisitos, escenarios y filas de RTM se ven afectados y actualízalos en el mismo cambio, o lista lo que falta. Para eso están las Skills de `.opencode/skills/`.
5. **Registra el uso de IA:** toda iteración relevante (extracción de reglas, modelado, redacción de specs) va a la bitácora del contexto con la plantilla de `docs/specs/prompt-logbook.md`, incluyendo lo que falló y cómo se corrigió.
6. **La IA del producto es complementaria:** nunca certifica inocuidad ni aprueba donaciones; su indisponibilidad no bloquea el flujo manual (RN-09).
7. **Sin marcas de autoría de IA** en commits, archivos ni PRs (sin `Co-Authored-By` de asistentes ni "Generated with…"). La entrega es académica y se presenta a nombre del equipo.

## 6. Git

- Ramas: `feature/identity-access`, `feature/donations-inventory`, `feature/reservations-logistics`, `feature/compliance-traceability` → `main` por PR en E1; desde E2, `→ develop → main`.
- Revisión cruzada antes de merge: Yeiner → Kelly → Jose → David → Yeiner (autor → revisor).
- Commits pequeños, en español, en imperativo y con prefijo de contexto cuando aplique: `docs(res): agrega escenarios de concurrencia en reservas`.
- La entrega se marca con el tag `v0.1.0` sobre `main`. No muevas tags publicados sin acuerdo del equipo.

## 7. Checklist antes de dar algo por terminado

- [ ] IDs consistentes entre `requirements.md`, `.feature` y `traceability.csv`.
- [ ] NFRs con P95/P99, RPS, disponibilidad y tolerancia a fallos.
- [ ] Términos del lenguaje ubicuo usados tal cual.
- [ ] Fuentes con URL y fecha para todo dato externo.
- [ ] Entrada en la bitácora del contexto si intervino IA.
