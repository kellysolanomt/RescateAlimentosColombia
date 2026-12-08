# Lista de verificación de calidad de la especificación: Donaciones e inventario (DON) — Entrega 2

**Propósito**: validar que la especificación esté completa y tenga calidad antes de pasar al plan
**Creada**: 2026-12-06
**Especificación**: [spec.md](../spec.md)

## Calidad del contenido

- [x] Sin detalles de implementación (lenguajes, frameworks, API)
- [x] Centrada en el valor para el usuario y las necesidades del negocio
- [x] Escrita para interesados no técnicos
- [x] Todas las secciones obligatorias completas

## Completitud de los requisitos

- [x] No quedan marcadores [NECESITA ACLARACIÓN]
- [x] Los requisitos son verificables y sin ambigüedad
- [x] Los criterios de éxito son medibles
- [x] Los criterios de éxito no dependen de la tecnología
- [x] Todos los escenarios de aceptación están definidos
- [x] Los casos borde están identificados
- [x] El alcance está delimitado
- [x] Las dependencias y los supuestos están identificados

## Preparación de la funcionalidad

- [x] Todos los requisitos funcionales tienen criterios de aceptación claros
- [x] Las historias de usuario cubren los flujos principales
- [x] La funcionalidad cumple los resultados medibles de los criterios de éxito
- [x] No se filtran detalles de implementación en la especificación

## Notas

- Los 3 marcadores `[NECESITA ACLARACIÓN]` se resolvieron con Kelly el 2026-12-06 (sección
  «Aclaraciones» de la spec): alertas sin correo en E2 (FR-014 a FR-018); correo pendiente si alcanza
  el tiempo; cierre y vencimiento, retiro y extensión del plazo documentados como futuro en Supuestos.
- Los nombres de eventos, puertos y códigos de error (`GestionInventario`, `InventarioLiberado`,
  `asignacion_no_comprometida`, …) son vocabulario del contrato ya acordado en la Fase 0
  (`docs/architecture/contratos-frontera.md`), no detalle de implementación; mismo criterio que la
  spec de CUM.
- SC-007 remite a los objetivos de NFR-DON-01/02 (P95/P99, RPS) porque la constitución exige NFR
  cuantitativos; son objetivos, no mediciones.
- Dependencias que van por PR a `shared/` (constitución, principio IV): el código de error por
  reutilizar una clave con otro contenido (ESC-DON-13; el *fake* actual devuelve la asignación
  original sin comparar la cantidad) y el puerto `CatalogoCategorias`.
