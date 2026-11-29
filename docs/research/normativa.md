# Marco normativo de la donación de alimentos en Colombia

RescateAlimentos Colombia · Contexto CUM (D-01) · Responsable: David · Fecha de consulta: 2026-11-29.

> Las citas son extractos cortos del texto oficial; para el texto íntegro, ver la URL de cada norma. Lo que va sin comillas es un resumen. Nada de esto es asesoría jurídica: es la base para derivar reglas de negocio candidatas.

## 1. Normas

### Ley 1990 de 2019: política para prevenir la pérdida y el desperdicio de alimentos

Texto: [Normograma INVIMA](https://normograma.invima.gov.co/compilacion/docs/ley_1990_2019.htm) · [SUIN / FAOLEX](https://faolex.fao.org/docs/pdf/col191213.pdf)

- **Art. 3:** fija el orden de prioridad: reducción → consumo humano → aprovechamiento de residuos orgánicos o energía → alimentación animal. La ley **no** tiene un artículo de definiciones.
- **Art. 8 (obligación general):**
  - Aplica a quienes producen o comercializan alimentos aptos para consumo humano, al por mayor o al detal.
  - Estas personas "estarán obligadas a no destruir, desnaturalizar o afectar la aptitud para el consumo humano de los alimentos" que tengan en inventario.
- **Art. 8, num. 2 (donación):** los alimentos aptos no comercializados se pueden entregar a título gratuito "preferentemente cinco (5) días antes de la fecha de vencimiento". Los receptores deben cumplir tres condiciones:
  - ser "organizaciones sin ánimo de lucro legalmente constituidas";
  - tener un objeto social que prevea la recolección y distribución gratuita de alimentos;
  - contar con "la logística requerida para la consecución, recepción, almacenamiento", separación, clasificación, conservación y distribución, "lo cual deberá ser certificado por la autoridad competente".

  El inciso segundo de este numeral fue derogado por la Ley 2536 de 2025, art. 13.
- **Art. 8, parágrafo 1:** la entrega "genera la aplicación de los beneficios reconocidos en el estatuto tributario para las donaciones".
- **Art. 8, parágrafo 2:** solo después de agotar la reducción y la donación se permite otro uso. Ese uso requiere "constancia por el revisor fiscal o contador público", con un tope del 3 %.
- **Art. 9:** beneficiarios prioritarios: menores de edad, mujeres gestantes y lactantes, tercera edad, personas con discapacidad, pobreza y pobreza extrema.
- **Art. 17 (sanciones, modificado por la Ley 2536 de 2025, art. 8):**
  - Las alcaldías sancionan a las personas jurídicas que incumplan los arts. 8 y 10.
  - Antes de sancionar hay un requerimiento con plazo de al menos 60 días.
  - Multas de 1 a 40 SMMLV según el tamaño de la empresa.
- **Art. 18:** "Las instituciones receptoras de los alimentos serán responsables del recibo, el almacenamiento y la calidad de los alimentos".

### Ley 2380 de 2024: incentivos a la donación a bancos de alimentos

Texto: [Normograma DIAN](https://normograma.dian.gov.co/dian/compilacion/docs/ley_2380_2024.htm)

- **Art. 2:**
  - Descuento tributario de hasta el 37 % del valor donado a bancos de alimentos que sean ESAL del régimen tributario especial.
  - Los costos de transporte deben ir "incluidos y desagregados por el donatario en el certificado de donación".
- **Art. 3:** exclusión de IVA para los alimentos donados a esos bancos.
- **Art. 5:** los alimentos donados deben "estar a satisfacción de los criterios para su recepción por parte de los bancos de alimentos" y seguir los lineamientos del art. 8 de la Ley 1990.

### Ley 2536 de 2025: lucha contra el hambre y la inseguridad alimentaria

Texto: [Normograma INVIMA](https://normograma.invima.gov.co/compilacion/docs/ley_2536_2025.htm)

- **Art. 6:** en un plazo de 6 meses, el Gobierno expedirá un decreto reglamentario con los procedimientos de donación para entidades públicas, incluidos los criterios para elegir donatarios. `[POR VERIFICAR]` si ya fue expedido.
- **Art. 7:** campañas de donación a cargo de entidades públicas y de ESAL que cumplan el num. 2 del art. 8 de la Ley 1990.
- **Art. 12:** "Ruta de Donación de Alimentos", un programa estatal "orientado a conectar de manera eficiente la oferta y la demanda de alimentos excedentarios". También crea el "Sello Alimentarte".
- **No se encontró** una obligación de registrar o reportar donaciones en una plataforma, **ni** una norma que permita donar alimentos vencidos.

  Algunas notas de prensa y resúmenes automáticos afirman lo contrario. Al revisar el texto no se confirmó, así que no se usa (ver la bitácora PL-CUM-01).

### Requisitos sanitarios

- `[POR VERIFICAR]` Resolución 2674 de 2013 (MinSalud), requisitos sanitarios de fabricación, almacenamiento, transporte y comercialización de alimentos, y normas de rotulado. Las tres leyes anteriores **no** fijan reglas de rotulado para donaciones.

## 2. Reglas de negocio candidatas (para `propuesta.md` §7)

| Regla | Origen | Tipo |
|---|---|---|
| RN-01 (precisada): solo reservan y reciben organizaciones receptoras que sean ESAL legalmente constituidas, cuyo objeto social prevea la distribución gratuita de alimentos y cuya logística esté certificada por la autoridad competente | Ley 1990 art. 8 num. 2 | Legal |
| RN-03 (aclarada): no se publican alimentos vencidos | Decisión de producto conservadora. **No** es una prohibición legal expresa | Producto |
| RN-10: la plataforma prioriza y alerta las donaciones publicadas con al menos 5 días antes del vencimiento | Ley 1990 art. 8 num. 2 ("preferentemente") | Legal (preferente) |
| RN-11: cada entrega cerrada genera un soporte con donante, receptora, lote, cantidades, fechas y costos de transporte desagregados, que sirve de insumo para el certificado de donación que emite la receptora | Ley 2380 art. 2; Ley 1990 art. 8 par. 1 | Legal (insumo) |
| RN-12: la plataforma no certifica la calidad ni la inocuidad. La responsabilidad del recibo, el almacenamiento y la calidad es de la receptora, y así se muestra al confirmar la recepción | Ley 1990 art. 18 | Legal |

## 3. Uso en el módulo de IA

Este documento y el texto de las normas son el corpus inicial para el RAG de prevalidación de donaciones (contexto CUM). Por eso las fuentes oficiales se versionan con su URL y su fecha.
