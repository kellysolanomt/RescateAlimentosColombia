# Validación de cierre de IAM — Entrega 1

Fecha: 2026-11-30 · Responsable: Yeiner.
Base validada: f4a751279452301434b476bd2763a07ddd0ce101. Los ajustes posteriores de este cierre solo documentan resultados y aclaran el texto de ESC-IAM-24.

## Sincronización e identidad

Fetch realizado. origin/main continúa en 0af7aa8: no hay cambios nuevos aprobados que integrar. PR 1 CUM, PR 2 RES y PR 3 DON siguen abiertos. No se fusionaron ramas pendientes en IAM ni se modificó main. La API autenticada confirma ARWAWINGUMU.

Ramas examinadas para copia temporal de integración:
- IAM: f4a751279452301434b476bd2763a07ddd0ce101.
- DON: fabe48f505de093f9aa6b169c38090d74f5e837e.
- RES: d7d64d3829129c25eccfafa0f9c93de5f82fd286.
- CUM: d22f6c461d8c1878e1b572736b6ce0753ff7b058.

La copia se ensambló con git archive/Expand-Archive en TEMP, no con un merge ni resolución de conflictos. Permite examinar consistencia de artefactos por carpeta, no prueba integración de código.

## Resultados ejecutados

| Comprobación | Resultado | Alcance |
|---|---|---|
| Auditor rtm-auditor de David sobre la rama IAM | 0 errores, 20 avisos; 7 requisitos / 32 escenarios / 7 filas | 3 contextos sin specs en esta rama, 10 RN no cubiertas fuera de IAM y 7 avisos de consolidada |
| Mismo auditor sobre copia con los cuatro contextos | 0 errores, 35 avisos | Los 35 son CONSOLIDADA_DESACTUALIZADA; las 35 filas de contexto todavía no están en la RTM global |
| Parser gherkin-official | 4 archivos aceptados, incluido IAM con 32 escenarios | Sintaxis Gherkin; no ejecución de pasos |
| quick_validate.py de skill-creator | “Skill is valid!” | Frontmatter y estructura de domain-modeler; no prueba semántica independiente |
| Mermaid Live Editor | SVG classDiagram y flowchart-v2 generados desde las dos fuentes IAM | Renderizado y etiquetas comprobados; no exportación PDF ni revisión de legibilidad a tamaño de informe |
| Editor y diff | Sin errores de diagnóstico ni espacios en la revisión | No sustituye la revisión humana de contenido |

Conteos de la copia temporal: CUM 10 requisitos/29 escenarios/10 filas; DON 11/41/11; IAM 7/32/7; RES 7/18/7. Total: 35 requisitos, 120 escenarios declarados, 35 filas. Los esquemas Gherkin pueden expandirse a más casos ejecutables; no confundir ambos conteos.

## Entorno y reproducción

Python 3.12.10 instalado funciona. Se creó un venv temporal fuera del repositorio con PyYAML 6.0.4 y gherkin-official 43.0.0. No se agregaron dependencias de producto. El intento anterior con Python 3.14 continúa registrado como fallo histórico, no como bloqueo actual.

Con un intérprete permitido y paquetes instalados, desde la raíz del repositorio:

```powershell
python -X utf8 .opencode/skills/rtm-auditor/scripts/audit_rtm.py --root .
```

El auditor está en la rama CUM hasta su integración. Se ejecutó su versión exacta extraída a TEMP sin alterar su código. No usar --write sobre la RTM del proyecto desde IAM: la consolidación corresponde a Jose.

Para quick_validate.py se usó -X utf8: la primera ejecución falló porque el script lee con codificación predeterminada cp1252; la ejecución UTF-8 pasó sin modificar el validador. El parser se ejecutó con lectura explícita UTF-8.

Las fuentes [domain.mmd](./domain.mmd) y [process.mmd](./process.mmd) se cargaron individualmente en https://mermaid.live. Se comprobaron los SVG generados y sus etiquetas. Hubo errores de carga del editor al mezclar accidentalmente entradas y al enviar configuración con tipo incorrecto; al cargar el archivo íntegro con configuración correcta renderizó. No se cambió la fuente para ocultar esos errores del procedimiento.

## Pendientes reales

- RTM global y cadena completa de Skills: consolidación coordinada por sus propietarios; cero errores locales no implica entrega global terminada.
- [Revisión de integración y CUM](https://github.com/kellysolanomt/RescateAlimentosColombia/pull/1#pullrequestreview-6122187731): diferencias semánticas que el auditor no detecta.
- Políticas documentales, membresías y carreras de suspensión siguen abiertas en el dominio. No afirmar que la implementación puede derivarse sin resolverlas.
- Revisión cruzada de Kelly, revisión del argumento de originalidad y aportes al PDF del Grupo 2.
- No hay pruebas de aplicación ejecutadas, latencias medidas ni impacto social medido.

## Actualización tras comentarios de Kelly y David

Base de revisión IAM: 52ee3d0; candidata: cambios de PL-IAM-06 en el mismo PR. DON actualizado a 9c701bc, CUM a f34b619, RES conserva d7d64d3. Resultados anteriores se conservan como históricos.

- IAM: 6 RF (5 MVP y 1 Posterior), 2 NFR, 37 escenarios y 8 filas RTM; 32 IDs previos conservados y 5 nuevos.
- Copia temporal de integración: CUM 10/31/10, DON 11/43/11, IAM 8/37/8 y RES 7/18/7. Total: 36 requisitos, 129 escenarios declarados y 36 filas.
- Auditor ejecutado: 0 errores / 36 avisos, todos CONSOLIDADA_DESACTUALIZADA. No se modificó la RTM global.
- Parser Gherkin acepta las cuatro versiones; cuenta escenarios y esquemas excluyendo Antecedentes. La primera salida de inspección contaba hijos del feature e incluía los antecedentes de CUM/DON; el conteo aquí corregido no los incluye.
- quick_validate.py acepta domain-modeler. Ver [cadena del caso común](../../../.opencode/skills/domain-modeler/evidence/cadena-rn01.md) para revalidación de antes/después y alcance.
- CUM corrigió los tres hallazgos publicados; no se mantiene el informe local desactualizado como especificación de IAM.

Continúan pendientes documentos admitidos y autoridad/vigencia de receptoras, gestión ampliada de membresías, carrera con suspensión, instante de snapshot y decisión del equipo sobre la suficiencia del argumento de originalidad. El mínimo del donante ya está concretado en MVP; no se marca Posterior.
