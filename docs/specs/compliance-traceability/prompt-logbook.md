# Bitácora de Prompt Engineering — CUM

Responsable: David. Plantilla: `../prompt-logbook.md`.

### PL-CUM-01 — Verificación normativa de la donación de alimentos

- **Fecha / autor / herramienta y modelo:** 2026-11-29 / David / `[COMPLETAR: herramienta y modelo]` con búsqueda web
- **Objetivo:** obtener las obligaciones legales vigentes sobre la donación de alimentos en Colombia para derivar reglas de negocio de CUM y sostener el argumento de originalidad.
- **Técnica aplicada y por qué:** primero búsqueda web con resumen del asistente; después **verificación contra la fuente primaria**, pidiendo citas textuales del normograma oficial con número de artículo y separando cita de resumen. En normativa, un resumen sin cita no es verificable.
- **Prompt inicial:** "Ley 2536 de 2025 donación de alimentos qué establece bancos de alimentos plataforma reporte"
- **Respuesta obtenida:** el resumen afirmó que la Ley 2536 de 2025 "deroga partes de la Ley 2380 de 2024: ya no estará prohibido donar alimentos que se encuentren vencidos, siempre y cuando estos sigan siendo seguros y aptos para el consumo humano". También citó multas "por destruir alimentos en buen estado", tomadas de notas de prensa.
- **Qué falló o quedó ambiguo:** la afirmación sobre alimentos vencidos venía de resúmenes secundarios, no del texto de la ley. Si se hubiera aceptado, RN-03 ("no publicar alimentos vencidos") habría parecido contraria a la ley.
- **Prompt refinado:** "Lee el texto oficial en el normograma (INVIMA/DIAN) de la Ley 1990 de 2019, la Ley 2380 de 2024 y la Ley 2536 de 2025 y reporta citas textuales con número de artículo sobre: art. 8 completo, requisitos de alimentos donados, certificados, sanciones, y cualquier norma sobre donar alimentos vencidos o reportar donaciones. Marca claramente qué es cita y qué es resumen."
- **Resultado válido y cómo se verificó:** según el texto oficial, **ninguna** de las tres leyes regula la donación de alimentos vencidos. La Ley 1990 art. 8 num. 2 solo dice "preferentemente cinco (5) días antes de la fecha de vencimiento". Las multas existen (Ley 1990 art. 17, modificado por la Ley 2536 art. 8) por incumplir los arts. 8 y 10, no como una sanción separada. Se verificó leyendo las tres normas en los normogramas oficiales.
- **Artefactos afectados:** `docs/research/normativa.md`; RN-03 (reclasificada como decisión de producto), RN-01 (precisada), RN-10, RN-11 y RN-12 (nuevas) en `docs/plan/propuesta.md` §7.

### PL-CUM-02 — Supuesto de originalidad

- **Fecha / autor / herramienta y modelo:** 2026-11-29 / David / `[COMPLETAR: herramienta y modelo]` con búsqueda web
- **Objetivo:** comprobar si existe una solución equivalente en Colombia (enunciado §2.a).
- **Técnica aplicada y por qué:** búsqueda abierta de alternativas y luego búsqueda dirigida al modelo de negocio de la más cercana. Para demostrar que no hay una alternativa *equivalente* hay que entender cómo funciona la que más se parece.
- **Prompt inicial:** "plataforma app donación excedentes alimentos Colombia rescate de alimentos"
- **Respuesta obtenida:** EatCloud (donación con IA y trazabilidad, aliada de ABACO), Cheaf (venta con descuento) y un trabajo de grado de la UNAD.
- **Qué falló o quedó ambiguo:** la propuesta inicial suponía que la diferenciación era "donación + reservas + trazabilidad". EatCloud ya cubre gran parte de eso, así que el argumento original no se sostenía.
- **Prompt refinado:** "EatCloud Colombia cómo funciona modelo de negocio costo empresas donantes fundaciones plataforma"
- **Resultado válido y cómo se verificó:** EatCloud es comercial (licencia por punto de donación y cobro por analítica, según Forbes y El Colombiano). La diferenciación se reformuló: libre acceso + cumplimiento normativo incorporado + donantes pequeños + reservas parciales. Quedan ítems `[POR VERIFICAR]` en el sitio oficial de EatCloud.
- **Artefactos afectados:** `docs/research/originalidad.md`; `docs/plan/propuesta.md` §10.
