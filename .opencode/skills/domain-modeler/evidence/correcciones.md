# Hallazgos y correcciones

## Hallazgo real sobre las specs

Al aplicar el caso común se observó que RF-IAM-04 requería tres criterios, pero ESC-IAM-17 solo aislaba la falta de logística certificada. El caso positivo con los tres criterios no demuestra que falte ESAL u objeto social y aun así se rechace.

Corrección: agregar ESC-IAM-31 y 32 y enlazarlos en requisitos/RTM, sin cambiar RN-01 ni crear un RF duplicado. Se conservó el modelo ya correcto.

## Resultado de la Skill

Los casos 1 y 2 se aplicaron con la definición inicial de la Skill. No hubo una versión anterior defectuosa ni una segunda ejecución corregida de la Skill; no se inventa una regresión para completar la evidencia. El defecto observado corresponde a cobertura de especificación.

Mejora futura: validación independiente en otro asistente y paso del mismo caso por las Skills de Kelly/Jose/David cuando estén integradas. No se presenta como realizada.

## Validación técnica limitada

El entorno bloqueó Python en la iteración previa mediante Control de aplicaciones. Por esa limitación conocida, quick_validate.py no se ejecutó en este bloque. Se inspeccionó el validador y se comprobaron por control estático nombre, frontmatter, descripción y referencias. Esto no equivale a ejecutar el validador ni certifica decisiones semánticas.

Fuentes Mermaid versionadas; no hay renderizador detectado en PATH, por lo que la revisión visual y sintáctica mediante motor Mermaid queda pendiente.

## Actualización de cierre — 2026-11-30

Se encontró Python 3.12.10 permitido. quick_validate.py pasó en venv temporal con PyYAML 6.0.4 usando -X utf8; la primera ejecución con cp1252 falló al leer comillas tipográficas. Auditor RTM y parser Gherkin también ejecutados. Los diagramas generaron SVG en Mermaid Live. La limitación anterior queda como registro histórico; véase [validación de cierre](../../../../docs/specs/identity-access/validacion-e1.md) para alcance y avisos. Esto no sustituye una evaluación semántica independiente de la Skill.
