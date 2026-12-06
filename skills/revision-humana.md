# Registro de revisión humana

Errores, inventos y desvíos que cometió la IA al diseñar o programar, y cómo los detectó y corrigió el equipo. Es la evidencia de control sobre la IA que pide la Entrega 2, y la fuente de la sección de limitaciones del informe.

**Cómo registrar:** una entrada por hallazgo real, en el momento en que se detecta. No se reconstruyen después ni se inventan. Un defecto sembrado a propósito para probar una Skill va en la evidencia de esa Skill, no aquí. Consolida Jose (J2-05); cada dueño escribe las entradas de su contexto.

**Categorías:** `api-inventada` (función, librería o parámetro que no existe) · `regla-rota` (contradice una spec o una ADR) · `contrato` (no coincide con OpenAPI, el catálogo de eventos o un puerto) · `prueba-enganosa` (pasa sin verificar lo que dice) · `perdida-contexto` (olvida una decisión ya tomada) · `seguridad` · `integracion` · `otro`.

## Plantilla

```markdown
### RH-<CTX>-NN — <título corto>

- **Fecha / autor:** AAAA-MM-DD · <integrante>
- **Herramienta y modelo:** <p. ej. OpenCode + modelo>
- **Qué se pidió:** <resumen del prompt o enlace a la sesión exportada>
- **Qué generó mal:** <descripción concreta; cita el código o el archivo>
- **Categoría:** <una de las de arriba>
- **Cómo se detectó:** <prueba, revisión de PR, Skill, ejecución real>
- **Corrección:** <nuevo prompt o instrucción dada a la IA; el código lo vuelve a generar la IA>
- **Evidencia:** <commit, PR, salida de prueba>
- **Lección / límite de la IA:** <qué dice esto sobre depender de la IA>
```

## Entradas

### RH-SHA-01 — Sonda de base de datos sin tiempo límite ante un servidor colgado

- **Fecha / autor:** 2026-12-05 · David
- **Herramienta y modelo:** Claude Code (Claude Opus 5.5)
- **Qué se pidió:** el núcleo `shared/` con respuesta 503 en ≤ 2 s ante la caída de PostgreSQL (NFR-RES-02, NFR-DON-02, NFR-IAM-02).
- **Qué generó mal:** solo configuró `connect_timeout` y `statement_timeout`. Con la base congelada (`docker compose pause db`), `GET /salud/lista` quedó esperando indefinidamente: el *ping* de una conexión ya abierta no tiene límite del lado del cliente, y `statement_timeout` lo aplica el servidor que no responde. Con el contenedor detenido, el 503 tardó 4 s, porque la resolución del nombre `db` se va hasta el DNS del equipo.
- **Categoría:** `regla-rota` (NFR de recuperación)
- **Cómo se detectó:** ejecución real con Docker Compose, simulando los tres modos de caída y midiendo con `curl`. Las pruebas unitarias pasaban, porque el error HTTP 503 se probaba con una excepción simulada.
- **Corrección:** se pidió agregar `tcp_user_timeout` y keepalives (cortes de red) y una sonda con tiempo límite propio de 1,5 s en un hilo aparte (servidor colgado). Medición posterior: 503 en 1,50 s con la base congelada y 1,50 s con el contenedor detenido; recuperación inmediata.
- **Evidencia:** PR de la Fase 0 (`shared/bd.py`).
- **Lección / límite de la IA:** probar el manejo de fallos con excepciones simuladas da una falsa seguridad (prueba engañosa); solo la caída real lo mostró. **Queda un límite abierto:** una petición normal (no la sonda) contra un servidor colgado puede esperar más de 2 s. Mitigarlo exige un tiempo límite por petición, decisión que queda para ADR-005/ADR-007.

### RH-DON-01 — Rama creada con seguimiento a la rama de otro integrante

- **Fecha / autor:** 2026-12-06 · Kelly
- **Herramienta y modelo:** Claude Code (Claude Opus 5.5)
- **Qué se pidió:** crear la rama de trabajo de DON para la Entrega 2 a partir de la rama de la Fase 0, para alinear las specs de DON con el contrato `GestionInventario` sin tocar la PR de la Fase 0.
- **Qué generó mal:** usó `git switch -c feature/donations-inventory-e2 origin/feature/fase-0-base`, que deja `feature/fase-0-base` como rama de seguimiento. Una sincronización posterior (`pull` + `push`) subió el commit de specs DON y un commit de merge a `feature/fase-0-base`, dentro de la PR de David.
- **Categoría:** `otro` (flujo de ramas de Git)
- **Cómo se detectó:** al revisar `git log --graph` y `git branch -vv` antes de seguir con ADR-001: la rama local tenía un merge inesperado y `origin/feature/fase-0-base` contenía los commits de DON.
- **Corrección:** se devolvió `feature/fase-0-base` al último commit de David con `git push --force-with-lease` (después de confirmar que no había commits nuevos suyos), se reconstruyó la rama de DON sin el merge, se quitó el seguimiento (`git branch --unset-upstream`) y se publicó con `git push -u origin feature/donations-inventory-e2`. Se avisó a David por si había hecho `pull` en ese intervalo.
- **Evidencia:** commit DON `0986d9d` (reaplicado como `da29632`), merge `801ff3f` retirado de `feature/fase-0-base`.
- **Lección / límite de la IA:** la IA ejecuta comandos de Git correctos en sintaxis pero sin prever sus efectos colaterales en un flujo de equipo (seguimiento implícito de ramas, sincronización del editor). Las operaciones que publican en el remoto se revisan con `git branch -vv` antes de cualquier `push`, y las ramas se crean con `--no-track`.
