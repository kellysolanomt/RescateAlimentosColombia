# Problema colombiano, criticidad y delimitación

RescateAlimentos Colombia · Y-01 · Yeiner · Fecha de consulta: 2026-11-30.

## 1. Evidencia y alcance de las cifras

| Fuente primaria | Dato y periodo | Uso correcto y límite |
|---|---|---|
| [DNP, estudio de 2016, copia institucional de MinSalud](https://www.minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/INEC/IGUB/perdida-y-desperdicio-de-alimentos-en-colombia-2016.pdf?ID=18402) | Estimación anual de pérdida y desperdicio: 9,76 millones de toneladas, 34 % de oferta; cuadro 4, p. 31 | Antecedente histórico nacional; no es medición de 2026 ni toneladas recuperables por el piloto. Distribución es solo una parte de la cadena. |
| [DANE, información PDA](https://www.dane.gov.co/index.php/estadisticas-por-tema/sociedad/pobreza-y-condiciones-de-vida/perdidas-y-desperdicios-de-alimentos-pda) | ENA con información recolectada en 2023 estima pérdidas en unidades agropecuarias | Existe información posterior a 2016. No reemplazar automáticamente el total DNP con una operación limitada a producción agropecuaria. |
| [DANE, boletín FIES 2025, publicado 21-may-2026](https://www.dane.gov.co/files/operaciones/FIES/bol-FIES-2025.pdf) | 21,1 % de hogares con inseguridad alimentaria moderada o grave; 3,4 % grave. Sección 3.1, p. 5 | Hogares, no porcentaje de toneladas ni personas. La medición refiere a dificultades de acceso; no demuestra que todo se resuelva redistribuyendo excedentes. |

En el estudio DNP, pérdida corresponde a eslabones anteriores y desperdicio a distribución/consumo. El MVP interviene coordinación de excedentes aptos entre establecimientos y receptoras: no promete resolver todas las pérdidas de producción, ni convertir todo residuo alimentario en donación.

Los datos son nacionales. No se dispone aquí de estimación específica de excedentes, demanda o capacidad logística de Funza, Mosquera y Madrid. Su selección es una delimitación conceptual del equipo, no una conclusión de representatividad estadística.

## 2. Problema de negocio abordable

Hipótesis de trabajo del proyecto: un establecimiento dispone de un excedente con cantidad y ventana de aprovechamiento limitadas; una receptora necesita saber qué puede retirar, cuánto tiene comprometido y quién confirmó la entrega. La oportunidad de software es coordinar esas decisiones y conservar evidencia verificable.

Es una hipótesis de dominio basada en el flujo acordado, pendiente de entrevistas con donantes y receptoras. No afirmar que sus procesos actuales necesariamente son informales, ineficientes o que ninguna plataforma los atiende: ver [comparación](./originalidad.md).

Ejemplo sintético: 40 panes publicados; reserva de 30; recogida de 10 con 20 faltantes. La especificación debe distinguir lo disponible, comprometido, entregado y recibido, sin ofrecer de nuevo el faltante ni contar automáticamente como desperdicio lo que no se recibió. El ejemplo proviene de acuerdos del equipo, no de observación de campo.

## 3. Criticidad y controles propuestos

La siguiente evaluación es cualitativa del equipo. No se midieron probabilidades ni se calculó una matriz de riesgo empírica.

| Riesgo | Consecuencia potencial | Control especificado / dueño |
|---|---|---|
| Representación indebida de una organización | Acceso a expedientes o apropiación de reservas | IAM: membresía, titularidad y revisión por perfil; RF-IAM-01, 03 y 04 |
| Aprobación sin criterios de receptora | Organización habilitada sin evidencia suficiente | IAM: revisión humana y negativos de cada criterio; RN-01 / RF-IAM-04 |
| Reserva concurrente excesiva | Dos receptoras esperan unidades inexistentes | DON/RES: compromiso atómico de inventario; RN-02 |
| Plazo o conservación incompatibles | Recogida que no cumple condiciones y potencial daño | DON/CUM/RES: elegibilidad, ventanas y novedades; IA consultiva, sin certificación sanitaria |
| Faltante, daño o recepción repetida | Cantidades/soportes e indicadores incorrectos | DON/RES/CUM: cantidades diferenciadas, idempotencia y auditoría |
| Caída de IAM o datos de permisos antiguos | Autorización indebida o flujo interrumpido | RF-IAM-05/NFR-IAM-02: no conceder permisos por defecto; carrera con suspensión pendiente |
| Exposición de documentos y credenciales | Pérdida de confidencialidad y confianza | IAM: autorización por organización y exclusión de secretos de eventos; retención documental pendiente |
| Impacto anunciado sin evidencia | Informe atribuye beneficio inexistente | Indicadores definidos, separados de métricas medidas; no prometer reducción nacional |

Los riesgos sanitarios no desaparecen por excluir cadena de frío. El recorte del piloto reduce complejidad, pero la plataforma no certifica inocuidad. La pertinencia normativa se mantiene en [la investigación de David](./normativa.md), sin sustituir su revisión jurídica ni cerrar criterios documentales pendientes.

## 4. Alcance, validación pendiente y éxito del piloto

MVP acordado: publicar lotes, reservar parcialmente, recoger directamente, confirmar recepción con novedades y auditar. No transporte de terceros, venta, optimización de rutas ni tratamiento de datos personales de beneficiarios finales. Frontend mínimo al final; IA operativa consultiva en CUM.

Antes de presentar resultados de campo: entrevistar establecimientos/receptoras, verificar categorías y capacidad de recogida, definir documentos de habilitación y acordar qué evidencia respalda el indicador de kg recibidos. Para E1, éxito verificable es coherencia de especificaciones, cobertura BDD y trazabilidad, no kilos realmente rescatados ni mejora nutricional demostrada.

## 5. Aporte de Yeiner al informe

El contexto nacional justifica estudiar la coordinación del rescate, pero no prueba que una nueva plataforma sea necesaria en esos municipios. La validación de la demanda y la comparación con alternativas son pendientes explícitos. Las specs de IAM convierten confianza y representación en reglas observables; el análisis no atribuye a la IA aprobación sanitaria ni verificación legal automática.
