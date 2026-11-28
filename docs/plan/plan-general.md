# Plan general — RescateAlimentos Colombia

UNAL · ISIA 2026-II · Equipo: Yeiner, Kelly, Jose y David

## Objetivo
Construir una plataforma de gestión logística y redistribución de excedentes alimentarios, principalmente de software tradicional, con IA complementaria según el alcance confirmado por el profesor.

## Responsabilidades permanentes
| Responsable | Módulo | Funcionalidades | Responsabilidad transversal |
|---|---|---|---|
| Yeiner | Usuarios, organizaciones y seguridad | Registro, autenticación, roles, permisos, verificación y perfiles | Seguridad e investigación del negocio |
| Kelly | Donaciones e inventarios | Publicación, categorías, lotes, cantidades, vencimientos, catálogo y movimientos | Arquitectura de datos y modelo de dominio |
| Jose | Reservas y logística | Reservas, concurrencia, idempotencia, transporte, recolección, entrega y cancelaciones | Contratos, Git y CI/CD |
| David | Cumplimiento, IA y trazabilidad | Validaciones documentales, auditoría, indicadores e IA complementaria | Evaluación de IA y calidad de especificaciones |

Cada propietario realiza análisis, diseño, frontend, backend, persistencia, pruebas y documentación de su módulo.

## Fases
1. Análisis y especificación DDD, SDD y BDD.
2. Arquitectura y contratos de integración.
3. Implementación paralela de módulos.
4. Pruebas unitarias y funcionales por propietario.
5. Integración incremental y pruebas end-to-end.
6. Seguridad, rendimiento y resiliencia.
7. CI/CD, despliegue y operación.
8. Documentación y sustentación.

## Trabajo paralelo
Acordar contratos, identificadores, estados, errores y convenciones antes de implementar. Usar monolito modular como propuesta inicial, adaptadores y mocks; no acceder directamente a tablas de otros módulos. Yeiner simula operaciones; Kelly simula identidad; Jose simula inventario y organizaciones; David simula donaciones y eventos. El contrato de reserva de inventario debe ser atómico y no una simple consulta de disponibilidad. Integrar mediante PR pequeños y pruebas de contrato. Cada propietario mantiene sus carpetas y migraciones; los cambios compartidos se acuerdan entre todos.

## Git y revisiones
| Autor | Rama | Revisor |
|---|---|---|
| Yeiner | feature/identity-access | Kelly |
| Kelly | feature/donations-inventory | Jose |
| Jose | feature/reservations-logistics | David |
| David | feature/compliance-traceability | Yeiner |

Flujo propuesto: feature/* → develop → main. Integración, despliegue y sustentación compartidos.

## Equilibrio y pendientes
Meta orientativa: 25 % del esfuerzo por integrante, no una medición. Revisar carga semanalmente; si logística o IA exceden el alcance, simplificar funcionalidades o redistribuir. Pendiente validar originalidad, normativa, alcance de IA en ejecución, stack y fechas de próximas entregas. Las fases posteriores se ajustarán a sus enunciados oficiales.
