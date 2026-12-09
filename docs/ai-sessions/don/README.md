# Sesiones de Kelly: DON, constitución y arquitectura

Sesiones de Claude Code (Claude Opus 5.5) de la Entrega 2 en las que Kelly delegó a la IA la especificación, la implementación y la arquitectura de DON (Donaciones e inventario), la constitución y la Skill `hexagonal-guard`, y revisó, decidió y aprobó lo generado. Siguen la propuesta del equipo para `docs/ai-sessions/`.

| Archivo | Fechas (UTC) | Bitácora que cubre | Cómo se obtuvo | Redacción |
|---|---|---|---|---|
| [2026-12-06-skill-hexagonal-guard-y-revision-pr-14.md](2026-12-06-skill-hexagonal-guard-y-revision-pr-14.md) | 6 dic, 21:18–23:20 | PL-DON-10, 12 y 13 (ADR-001, Skill `hexagonal-guard`, RH-SHA-02) | Conversión del registro | 1 ruta personal |
| [2026-12-06-constitucion.md](2026-12-06-constitucion.md) | 6 dic, 23:27–23:31 | PL-DON-14 (`/speckit-constitution`) | Conversión del registro | 1 ruta personal |
| [2026-12-06-revision-pr-13.md](2026-12-06-revision-pr-13.md) | 7 dic, 00:01–00:08 | Revisión de la PR #13 (ADR-004, ADR-007 y *outbox*); origen de RH-SHA-04 | Conversión del registro | Ninguna |
| [2026-12-06-specify-y-clarify-don.md](2026-12-06-specify-y-clarify-don.md) | 7 dic, 01:19–03:23 | PL-DON-15, 16 y 17 (revisión de la PR #14, `/speckit-specify`, `/speckit-clarify`) | Conversión del registro | 1 ruta personal |
| [2026-12-06-spec-writer-escenarios-del-clarify.md](2026-12-06-spec-writer-escenarios-del-clarify.md) | 7 dic, 03:40–03:44 | PL-DON-18 (Skill `spec-writer`) | Conversión del registro | Ninguna |
| [2026-12-06-plan-don.md](2026-12-06-plan-don.md) | 7 dic, 03:48–04:11 | PL-DON-19 y 20 (`/speckit-plan`, idempotencia por reserva) | Conversión del registro | 4 rutas personales |
| [2026-12-06-al-07-tareas-analisis-e-implementacion.txt](2026-12-06-al-07-tareas-analisis-e-implementacion.txt) | 7 dic, 04:12–23:14 | PL-DON-21 a 24 (`/speckit-tasks`, `/speckit-analyze`, `/speckit-implement` hasta el punto de parada 2) | `/export` | Ninguna |
| [2026-12-07-bdd-pytest-bdd-fase-10.md](2026-12-07-bdd-pytest-bdd-fase-10.md) | 8 dic, 03:57–04:03 | PL-DON-27 (BDD con pytest-bdd) | Conversión del registro | 2 rutas personales |
| [2026-12-07-al-08-integracion-arquitectura-y-revisiones.md](2026-12-07-al-08-integracion-arquitectura-y-revisiones.md) | 7 dic 23:16 – 9 dic 01:35 | PL-DON-25, 26, 28 y 29 (pruebas de CUM, IAM y RES con el inventario real; P-DON-01; C4 de componentes; modelo de datos; ESC-DON-38; revisiones de las PR #15, #16, #19, #20 y #23 a #26) | Conversión del registro | 33 rutas personales |

## Qué se cambió frente al registro

- **Origen:** solo una sesión se exportó con `/export` mientras estaba abierta. Las demás ya estaban cerradas, y `/export` solo funciona en la sesión en curso: se convirtieron a Markdown desde el registro JSONL que guarda Claude Code, con el mismo criterio que la sesión 2 de CUM. La última es la continuación de la sesión exportada en `.txt` y empieza justo después de ese `/export`, así que no se repite nada.
- **Mensajes del usuario y respuestas de la IA:** literales, sin corregir la redacción. El texto pegado en la conversación (mensajes de compañeros o prompts largos) queda entre las marcas `[Texto pegado]` y `[Fin del texto pegado]`.
- **Herramientas:** de cada una queda una línea con su nombre y su descripción, sin la salida, que repetía archivos del repositorio y resultados de pruebas.
- **Omitido:** el razonamiento interno de la IA (bloques *thinking*), los recordatorios del sistema que la herramienta agrega a los mensajes y la salida de los comandos locales como `/export`. No hubo subagentes, y en los tramos convertidos no hubo compactación por límite de contexto.
- **Datos sensibles:** las rutas de la carpeta personal fuera del repositorio se reemplazaron por `[REDACTADO]`. Las rutas dentro del repositorio quedan relativas a él. No había correos reales, claves ni tokens; los correos ficticios de las pruebas (`@example.org`) se dejaron literales.

## Lo que no tiene sesión exportada

- **PL-DON-09** (5 de diciembre) y **PL-DON-11** (ADR-002): no se encontró su registro entre las sesiones de Claude Code de este proyecto. La bitácora conserva lo que se pidió, lo que falló y cómo se verificó.
- **PL-DON-01 a 08** son de la Entrega 1.

Las iteraciones se describen en la [bitácora de DON](../../specs/donations-inventory/prompt-logbook.md) (`PL-DON-NN`) y los errores corregidos, en el [registro de revisión humana](../../../skills/revision-humana.md) (`RH-DON-NN`).
