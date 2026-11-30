# Bitácora de IAM — Yeiner

## PL-IAM-01 — Modelado inicial y habilitación por perfil

- **Fecha / autor / herramienta y modelo:** 2026-11-30 / Yeiner / Codex / GPT-6 (variante no expuesta).
- **Objetivo:** producir el primer modelo IAM respetando responsabilidades y contratos de DON, RES y CUM.
- **Técnica aplicada y por qué:** rol con restricciones y contexto del repositorio; separar reglas adoptadas de decisiones pendientes evita convertir supuestos en acuerdos.
- **Prompt inicial:** reformulación preparada por el asistente, conservada literalmente y aplicada en [prompts/PL-IAM-01.md](./prompts/PL-IAM-01.md). La autorización original del usuario también se conserva allí.
- **Respuesta obtenida:** [domain.md](./domain.md), salida completa. Extracto: «La autenticación identifica al usuario; la autorización combina usuario activo, membresía, rol, organización titular y verificación vigente».
- **Ambigüedades encontradas en las entradas:** RN-01 exige verificación al publicar, pero DON deja P-DON-01 abierto; los criterios de receptora no definen los del donante. RES exige estado vigente, pero no resuelve la carrera con una suspensión. CUM necesita datos históricos, no solo una consulta de datos actuales.
- **Tratamiento aplicado:** conservar la exigencia de RN-01 y marcar los criterios del donante como pendientes; separar perfiles; documentar concurrencia y foto histórica como contratos por acordar. No se modificaron specs ajenas.
- **Prompt refinado posterior:** no hubo segunda ejecución en esta entrada. No se simula una iteración ni un defecto de salida inexistente. La siguiente revisión, cuando ocurra, conservará su prompt y resultado real.
- **Resultado y verificación:** contraste documental con AGENTS.md, planes y contratos de las tres ramas remotas. El modelo no autoriza autorregistro administrativo, no convierte la IA en certificador y no aplica ESAL al donante. Revisión documental, sin pruebas de aplicación ni validación normativa externa.
- **Artefactos afectados:** domain.md y este registro; reglas RN-01/RN-08. RF/NFR/BDD/RTM todavía pendientes; no se atribuye cobertura inexistente.
- **Limitaciones:** requiere revisión de Kelly y acuerdos de integración. No satisface aún la meta de 2–3 iteraciones reales de la entrega.
