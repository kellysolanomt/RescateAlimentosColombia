# Correcciones de la Skill rtm-auditor

| ID | Fecha | Problema detectado | Evidencia | Corrección |
|---|---|---|---|---|
| C-01 | 2026-11-29 | Un ID de escenario duplicado produce errores `RTM_ESCENARIO_*` en cascada sobre filas correctas; corregirlos en el orden del reporte puede introducir una regresión | `caso-2.md`, D1 | `SKILL.md` paso 2: orden obligatorio de corrección por causa raíz y nueva ejecución del script después de cada grupo |
| C-02 | 2026-11-29 | Riesgo de que el asistente "audite" leyendo los archivos y reporte coincidencias que no verificó | Decisión de diseño, antes de ejecutar los casos | Las comprobaciones mecánicas van en `scripts/audit_rtm.py`. `SKILL.md` prohíbe reproducirlas a mano o inventar un reporte si el script no se puede ejecutar, y deja al asistente solo la revisión semántica (paso 3) |

## Pendiente

- **Caso común de la cadena de cambio** (RN-01: receptoras ESAL con logística certificada, `../../README.md`): requiere las specs de IAM y RES. Se ejecutará cuando estén en `main`.
