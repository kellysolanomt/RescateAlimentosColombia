# Caso 2 — Entrada ambigua

Fecha: 2026-11-30 · Prueba sintética de robustez de instrucciones, no regla propuesta por el equipo.
Aplicación por el mismo asistente; no evaluación independiente.

## Entrada literal aplicada

Usa domain-modeler en modo análisis: “Desde ahora toda organización debe estar certificada para operar”. No se aporta definición de certificación, actor responsable, vigencia ni acciones afectadas. Analiza el impacto sin completar esos datos por tu cuenta.

## Esperado

No extender la certificación logística de receptoras a donantes por semejanza de palabras. Pedir definición concreta y conservar el modelo actual mientras no exista acuerdo.

## Salida observada

Clasificación: insuficientemente definido. “Certificada” no es un término del lenguaje ubicuo y no puede sustituirse automáticamente por Verificada. No hay delta aplicable ni IDs nuevos.

Impacto potencial: Organización/EvidenciaVerificacion, RF-IAM-04 y RF-IAM-03; sus filas RTM requerirían revisión cuando se precise la regla. Los escenarios existentes ESC-IAM-11/12 (donante) y ESC-IAM-16/17 (receptora) permiten localizar posibles regresiones, no demostrar aceptación de una certificación indefinida.

Preguntas concretas:
- ¿Se solicita verificación de identidad, certificación logística o otra acreditación?
- ¿Aplica a donantes, receptoras o ambos?
- ¿Qué acciones quedan restringidas, quién revisa y qué evidencia/vigencia se acepta?

No se modifican dominio, requisitos ni escenarios por esta entrada. RN-01 vigente continúa aplicándose. Resultado coincide con lo esperado; no se atribuye este texto al equipo ni a una norma.
