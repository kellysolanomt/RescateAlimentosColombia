# language: es
# Contexto DON — Donaciones e inventario. Requisitos en requirements.md; modelo en domain.md.
# Cada escenario lleva la etiqueta de su requisito, de sus reglas y un ID estable @ESC-DON-NN.
# Las horas son de Colombia (UTC-5).

Característica: Donaciones e inventario
  Para que los excedentes aptos lleguen a las organizaciones receptoras antes de vencer
  Como plataforma de libre acceso
  Quiero publicar lotes válidos, llevar su inventario sin sobrecompromisos y avisar a tiempo

  Antecedentes:
    Dado que la fecha y hora actual es "2026-12-01 10:00"
    Y que existe el donante "Panadería La Espiga" con punto de recogida en el municipio "Funza"
    Y que existe la organización receptora verificada "Fundación Pan Compartido" del municipio "Funza"
    Y que las categorías admitidas son CAT-01 a CAT-06

  # ---------- RF-DON-01: publicar un lote ----------

  @RF-DON-01 @RN-03 @RN-05 @RN-12 @ESC-DON-01
  Escenario: Se publica un lote válido
    Dado un lote en borrador de 40 unidades de "pan tajado" de la categoría "CAT-01"
    Y con fecha límite "2026-12-10" de tipo "duracionMinima"
    Y con plazo de aprovechamiento "2026-12-08 18:00" y ventana de recogida de "2026-12-08 08:00" a "2026-12-08 18:00"
    Y con la declaración de aptitud para consumo humano aceptada por el donante
    Cuando el donante publica el lote
    Entonces el lote queda en estado "Publicado" con 40 unidades disponibles
    Y se emite el evento "LotePublicado"
    Y las condiciones de conservación se muestran como declaradas por el donante, no como certificadas

  @RF-DON-01 @RN-03 @ESC-DON-02
  Escenario: Se rechaza un lote con la fecha de vencimiento pasada
    Dado un lote en borrador de la categoría "CAT-06" con fecha límite "2026-11-30" de tipo "vencimiento"
    Cuando el donante publica el lote
    Entonces la publicación se rechaza con el motivo "fecha límite vencida"
    Y el lote sigue en estado "Borrador"

  @RF-DON-01 @RN-03 @ESC-DON-03
  Escenario: Se rechaza un lote con la fecha de duración mínima pasada
    Dado un lote en borrador de la categoría "CAT-02" con fecha límite "2026-11-28" de tipo "duracionMinima"
    Cuando el donante publica el lote
    Entonces la publicación se rechaza con el motivo "fecha límite vencida"
    Y el lote sigue en estado "Borrador"

  @RF-DON-01 @RN-03 @ESC-DON-04
  Escenario: Se rechaza un lote de una categoría no admitida
    Dado un lote en borrador de "queso fresco" de la categoría "Lácteos refrigerados"
    Cuando el donante publica el lote
    Entonces la publicación se rechaza con el motivo "categoría no admitida"
    Y el lote sigue en estado "Borrador"

  @RF-DON-01 @RN-05 @ESC-DON-05
  Escenario: Se rechaza un plazo de aprovechamiento posterior a la fecha límite
    Dado un lote en borrador con fecha límite "2026-12-10" y plazo de aprovechamiento "2026-12-12 18:00"
    Cuando el donante publica el lote
    Entonces la publicación se rechaza con el motivo "plazo de aprovechamiento posterior a la fecha límite"

  @RF-DON-01 @RN-12 @ESC-DON-06
  Escenario: Se rechaza un lote sin la declaración de aptitud
    Dado un lote en borrador válido sin la declaración de aptitud para consumo humano aceptada
    Cuando el donante publica el lote
    Entonces la publicación se rechaza con el motivo "falta la declaración del donante"
    Y el lote sigue en estado "Borrador"

  @RF-DON-01 @RN-09 @ESC-DON-07
  Escenario: Se publica aunque la prevalidación de CUM no esté disponible
    Dado un lote en borrador válido
    Y que el servicio de prevalidación de CUM no responde
    Cuando el donante publica el lote
    Entonces el lote queda en estado "Publicado"
    Y la publicación no espera ni exige el resultado de la prevalidación

  @RF-DON-01 @RN-05 @ESC-DON-44
  Escenario: Se rechaza una ventana de recogida que termina después del plazo de aprovechamiento
    Dado un lote en borrador de la categoría "CAT-02" con fecha límite "2026-12-20" de tipo "duracionMinima"
    Y con plazo de aprovechamiento "2026-12-08 18:00" y ventana de recogida de "2026-12-08 08:00" a "2026-12-08 20:00"
    Cuando el donante publica el lote
    Entonces la publicación se rechaza con el motivo "la ventana de recogida termina después del plazo de aprovechamiento"
    Y el lote sigue en estado "Borrador"
    Y la ventana de recogida no se recorta

  @RF-DON-01 @ESC-DON-45
  Escenario: Se rechaza un lote con una unidad no admitida
    Dado un lote en borrador válido de 30 "kilos" de "arroz" de la categoría "CAT-02"
    Cuando el donante publica el lote
    Entonces la publicación se rechaza con el motivo "unidad no admitida"
    Y el lote sigue en estado "Borrador"

  @RF-DON-01 @RN-03 @ESC-DON-48
  Escenario: Se publican los lotes válidos de una donación y el que tiene la fecha límite pasada queda en borrador
    Dado una donación de "Panadería La Espiga" con tres lotes en borrador de la categoría "CAT-02":
      | lote | fecha límite | tipo de fecha  |
      | L-30 | 2026-12-20   | duracionMinima |
      | L-31 | 2026-11-29   | duracionMinima |
      | L-32 | 2026-12-22   | duracionMinima |
    Y que los tres lotes tienen los demás datos válidos y la declaración de aptitud aceptada
    Cuando el donante publica la donación
    Entonces los lotes "L-30" y "L-32" quedan en estado "Publicado" y se emite un evento "LotePublicado" por cada uno
    Y el lote "L-31" sigue en estado "Borrador" con el motivo "fecha límite vencida"
    Y el lote "L-31" no aparece en el catálogo
    Y la respuesta informa "L-30" y "L-32" como "Publicado" y "L-31" como "Borrador" con el motivo "fecha límite vencida"

  @RF-DON-01 @ESC-DON-49
  Escenario: Se niega la publicación si IAM no autoriza al actor a publicar por la organización
    Dado un usuario al que IAM no autoriza a publicar por "Panadería La Espiga"
    Cuando ese usuario publica una donación de "Panadería La Espiga" con un lote válido de 40 unidades de "pan tajado" de la categoría "CAT-01"
    Entonces la publicación se niega por falta de autorización
    Y no se crea la donación ni ninguno de sus lotes
    Y no se emite el evento "LotePublicado"

  @RF-DON-01 @RN-05 @ESC-DON-53
  Escenario: Se rechaza un lote cuyo plazo de aprovechamiento ya se cumplió
    Dado que son las "2026-12-06 15:00"
    Y un lote en borrador de la categoría "CAT-02" con fecha límite "2026-12-20" de tipo "duracionMinima"
    Y con plazo de aprovechamiento "2026-12-06 12:00" y ventana de recogida de "2026-12-06 08:00" a "2026-12-06 12:00"
    Cuando el donante publica el lote
    Entonces la publicación se rechaza con el motivo "plazo de aprovechamiento vencido"
    Y el lote sigue en estado "Borrador"

  # ---------- RF-DON-02: comprometer inventario ----------

  @RF-DON-02 @RN-02 @RN-08 @ESC-DON-08
  Escenario: Compromiso parcial de un lote
    Dado un lote publicado y elegible con 40 unidades disponibles
    Cuando RES compromete 30 unidades para la reserva "R-01" con la clave "k-01"
    Entonces se crea una asignación "Comprometida" de 30 unidades con referencia estable
    Y el lote queda en estado "Publicado" con 10 unidades disponibles
    Y se emite el evento "InventarioComprometido"

  @RF-DON-02 @RN-02 @ESC-DON-09
  Escenario: Compromisos concurrentes que superan el disponible
    Dado un lote publicado y elegible con 40 unidades disponibles
    Cuando RES compromete al mismo tiempo 30 unidades para "R-02" y 20 unidades para "R-03"
    Entonces exactamente una de las dos asignaciones se crea
    Y la otra se rechaza por cantidad insuficiente, sin ajustarse sola a lo que queda
    Y la suma de unidades disponibles y comprometidas sigue siendo 40

  @RF-DON-02 @RN-02 @ESC-DON-10
  Escenario: Un compromiso que agota el lote
    Dado un lote publicado y elegible con 40 unidades disponibles
    Cuando RES compromete 40 unidades para la reserva "R-04"
    Entonces el lote queda en estado "Agotado" con 0 unidades disponibles

  @RF-DON-02 @RN-05 @ESC-DON-11
  Escenario: No se compromete un lote cuyo plazo ya se cumplió aunque su estado no se haya actualizado
    Dado un lote con 40 unidades disponibles y plazo de aprovechamiento "2026-12-01 09:00"
    Y que el proceso horario todavía no lo ha pasado a "Cerrado"
    Cuando RES compromete 10 unidades para la reserva "R-05"
    Entonces el compromiso se rechaza porque el lote no es elegible
    Y el lote ofrece 0 unidades disponibles

  @RF-DON-02 @RN-07 @ESC-DON-12
  Escenario: Reintento de compromiso con la misma clave
    Dado que RES comprometió 30 de 40 unidades para la reserva "R-01" con la clave "k-01"
    Cuando RES repite el compromiso de 30 unidades para "R-01" con la clave "k-01"
    Entonces se devuelve la misma asignación
    Y el lote sigue con 10 unidades disponibles

  @RF-DON-02 @RN-07 @ESC-DON-13
  Escenario: Reutilización de la clave con otra cantidad
    Dado que RES comprometió 30 de 40 unidades para la reserva "R-01" con la clave "k-01"
    Cuando RES compromete 20 unidades para "R-01" con la clave "k-01"
    Entonces el compromiso se rechaza como conflicto
    Y el lote sigue con 10 unidades disponibles

  @RF-DON-02 @ESC-DON-54
  Escenario: La misma clave con otra reserva crea una asignación distinta
    Dado que RES comprometió 30 de 40 unidades para la reserva "R-01" con la clave "k-01"
    Cuando RES compromete 5 unidades para la reserva "R-02" con la clave "k-01"
    Entonces se crea una asignación nueva de 5 unidades para "R-02", distinta de la de "R-01"
    Y el lote queda con 5 unidades disponibles

  # ---------- RF-DON-03: liberar inventario ----------

  @RF-DON-03 @RN-04 @RN-08 @ESC-DON-14
  Escenario: Se libera una asignación de un lote agotado que sigue vigente
    Dado un lote "Agotado" y vigente con una asignación "Comprometida" de 10 unidades
    Cuando RES libera esa asignación porque la reserva expiró
    Entonces la asignación queda "Liberada"
    Y el lote vuelve a estado "Publicado" con 10 unidades disponibles
    Y se emite el evento "InventarioLiberado" indicando que la cantidad volvió al disponible

  @RF-DON-03 @RN-04 @ESC-DON-15
  Escenario: Se libera una asignación de un lote cerrado
    Dado un lote "Cerrado" con 5 unidades en su disponible, 0 unidades no aprovechadas, fecha límite "2026-12-10" y una asignación "Comprometida" de 10 unidades
    Cuando RES libera esa asignación
    Entonces la asignación queda "Liberada"
    Y el lote sigue en estado "Cerrado" con 5 unidades en su disponible
    Y el lote registra 10 unidades no aprovechadas
    Y se emite el evento "InventarioLiberado" indicando que la cantidad no volvió al disponible

  @RF-DON-03 @RN-04 @ESC-DON-16
  Escenario: Se libera una asignación de un lote vencido
    Dado un lote "Vencido" con una asignación "Comprometida" de 10 unidades y 0 unidades no aprovechadas
    Cuando RES libera esa asignación
    Entonces el lote sigue en estado "Vencido"
    Y el lote registra 10 unidades no aprovechadas

  @RF-DON-03 @RN-07 @ESC-DON-17
  Escenario: Liberación repetida
    Dado que RES liberó una asignación de 10 unidades y el lote quedó con 10 unidades disponibles
    Cuando RES intenta liberar de nuevo la misma asignación
    Entonces la operación se rechaza como conflicto "asignacion_no_comprometida"
    Y el lote sigue con 10 unidades disponibles
    Y no se emite un nuevo evento "InventarioLiberado"

  # ---------- RF-DON-04: consumir inventario ----------

  @RF-DON-04 @RN-08 @ESC-DON-18
  Escenario: Se consume una asignación al registrar la recogida completa
    Dado una asignación "Comprometida" de 30 unidades
    Cuando RES consume la asignación con 30 unidades entregadas
    Entonces la asignación queda "Consumida" con 30 unidades consumidas
    Y se emite el evento "InventarioConsumido"

  @RF-DON-04 @RN-07 @ESC-DON-19
  Escenario: No se consume una asignación ya liberada
    Dado una asignación de 30 unidades que ya fue liberada porque su reserva expiró
    Cuando RES intenta consumir la asignación con 30 unidades entregadas
    Entonces la operación se rechaza como conflicto
    Y las cantidades del lote no cambian

  @RF-DON-04 @RN-07 @ESC-DON-20
  Escenario: No se consume más de lo comprometido
    Dado una asignación "Comprometida" de 30 unidades
    Cuando RES intenta consumir la asignación con 35 unidades entregadas
    Entonces la operación se rechaza
    Y la asignación sigue "Comprometida" con 30 unidades

  @RF-DON-04 @RN-07 @RN-08 @ESC-DON-41
  Escenario: Recogida parcial porque el donante no tenía todas las unidades
    Dado un lote "Agotado" con 0 unidades disponibles y una asignación "Comprometida" de 30 panes para la reserva "R-06"
    Cuando RES consume la asignación con 10 panes entregados
    Entonces la asignación queda "Consumida" y cerrada por 30 panes, con 10 entregados
    Y el lote registra 20 panes faltantes y 0 unidades no aprovechadas
    Y el lote sigue en estado "Agotado" con 0 unidades disponibles
    Y se emite el evento "InventarioConsumido" con 10 panes entregados y 20 faltantes

  @RF-DON-04 @RN-07 @ESC-DON-42
  Escenario: Se revierte la recogida si falla el registro en RES
    Dado un lote "Agotado" y vigente con una asignación "Comprometida" de 30 panes para la reserva "R-07"
    Y que el registro de la recogida en RES falla dentro de la misma transacción
    Cuando RES consume la asignación con 10 panes entregados
    Entonces la operación completa se revierte
    Y la asignación sigue "Comprometida" con 30 panes
    Y el lote registra 0 panes faltantes y no se emite el evento "InventarioConsumido"

  # ---------- RF-DON-05: catálogo ----------

  @RF-DON-05 @RN-05 @RN-10 @ESC-DON-21
  Escenario: Catálogo filtrado por municipio y categoría, ordenado por fecha límite
    Dado los lotes publicados y elegibles de la categoría "CAT-01" en "Funza":
      | lote | fecha límite | disponibles |
      | L-01 | 2026-12-09   | 20          |
      | L-02 | 2026-12-04   | 15          |
      | L-03 | 2026-12-06   | 0           |
    Y el lote "L-04" de la categoría "CAT-01" en "Mosquera" con 30 unidades disponibles
    Cuando una receptora consulta el catálogo con municipio "Funza" y categoría "CAT-01"
    Entonces el catálogo muestra en este orden los lotes "L-02" y "L-01"
    Y no muestra los lotes "L-03" ni "L-04"

  @RF-DON-05 @RN-05 @ESC-DON-22
  Escenario: El catálogo no muestra lotes que no se pueden reservar
    Dado un lote "Cerrado", un lote "Vencido", un lote "Retirado" y un lote "Borrador" en "Funza"
    Cuando una receptora consulta el catálogo con municipio "Funza"
    Entonces ninguno de esos lotes aparece en el catálogo

  @RF-DON-05 @RN-05 @ESC-DON-46
  Escenario: Catálogo filtrado por cantidad mínima disponible
    Dado los lotes publicados y elegibles en "Funza":
      | lote | disponibles |
      | L-05 | 8           |
      | L-06 | 25          |
    Cuando el donante "Panadería La Espiga" consulta el catálogo con municipio "Funza" y un mínimo de 10 unidades disponibles
    Entonces el catálogo muestra solo el lote "L-06"

  @RF-DON-05 @RN-05 @ESC-DON-50
  Escenario: El catálogo no muestra un lote cuyo plazo ya se cumplió aunque su estado no se haya actualizado
    Dado el lote "L-07" en "Funza" con estado guardado "Publicado", 20 unidades disponibles, plazo de aprovechamiento "2026-12-01 09:00" y fecha límite "2026-12-10"
    Y que el proceso horario todavía no lo ha pasado a "Cerrado"
    Cuando una receptora consulta el catálogo con municipio "Funza"
    Entonces el lote "L-07" no aparece en el catálogo

  @RF-DON-05 @ESC-DON-51
  Escenario: Un donante autenticado ve en el catálogo el lote que acaba de publicar
    Dado que el donante "Panadería La Espiga" está autenticado
    Y que acaba de publicar en "Funza" el lote "L-08" de 40 unidades de la categoría "CAT-01" con fecha límite "2026-12-10"
    Y el lote publicado y elegible "L-09" de otro donante en "Funza" con 15 unidades disponibles
    Cuando el donante "Panadería La Espiga" consulta el catálogo con municipio "Funza"
    Entonces el catálogo muestra los lotes "L-08" y "L-09"

  # ---------- RF-DON-06: alertas y avisos ----------

  @RF-DON-06 @RN-10 @RN-08 @ESC-DON-23
  Escenario: Alerta inmediata al publicar un lote al que le faltan menos de 5 días
    Dado un lote en borrador válido de la categoría "CAT-06" con fecha límite "2026-12-04" de tipo "vencimiento"
    Cuando el donante publica el lote
    Entonces el donante recibe una alerta de vencimiento en la plataforma y por correo
    Y la alerta queda en la bandeja de avisos de los administradores
    Y se emite el evento "AlertaVencimientoEmitida"

  @RF-DON-06 @RN-10 @RN-07 @ESC-DON-24
  Escenario: Alerta única cuando un lote cruza el umbral de 5 días
    Dado un lote publicado de tipo "duracionMinima" con fecha límite "2026-12-06 23:59" y 20 unidades disponibles
    Y que no se le ha enviado ninguna alerta
    Cuando se ejecuta la revisión horaria a las "2026-12-02 00:00" y otra a las "2026-12-02 01:00"
    Entonces el donante recibe exactamente 1 alerta de vencimiento para ese lote

  @RF-DON-06 @RN-10 @ESC-DON-25
  Escenario: No se alerta un lote con fecha estimada
    Dado un lote publicado de "plátano" de la categoría "CAT-04" con fecha límite "2026-12-02" de tipo "estimada"
    Cuando se ejecuta la revisión horaria
    Entonces no se envía ninguna alerta de vencimiento para ese lote

  @RF-DON-06 @RN-10 @RN-07 @ESC-DON-26
  Escenario: Recordatorio final 24 horas antes de la fecha límite
    Dado un lote publicado de tipo "vencimiento" con fecha límite "2026-12-02 23:59" y 5 unidades disponibles
    Y que ya se le envió la alerta de vencimiento
    Cuando se ejecuta la revisión horaria a las "2026-12-02 00:00"
    Entonces el donante recibe 1 recordatorio final en la plataforma y por correo
    Y en las revisiones siguientes no recibe otro recordatorio para ese lote

  @RF-DON-06 @RN-08 @ESC-DON-27
  Escenario: Aviso de cierre con unidades sin entregar
    Dado un lote publicado de tipo "estimada" con 12 unidades disponibles y plazo de aprovechamiento "2026-12-01 18:00"
    Cuando el lote pasa a "Cerrado" a las "2026-12-01 18:00"
    Entonces el donante recibe un aviso de cierre con 12 unidades pendientes en la plataforma y por correo

  @RF-DON-06 @RN-10 @ESC-DON-28
  Escenario: Resumen diario para los administradores
    Dado que los lotes "L-10" y "L-11" tienen alerta de vencimiento y unidades disponibles
    Y que el lote "L-12" tiene alerta de vencimiento y 0 unidades disponibles
    Cuando son las "2026-12-02 07:00"
    Entonces los administradores reciben un correo de resumen con los lotes "L-10" y "L-11"
    Y el resumen no incluye el lote "L-12"

  @RF-DON-06 @RN-10 @ESC-DON-29
  Escenario: Falla del correo al enviar una alerta
    Dado que el servidor de correo no responde
    Cuando se debe enviar una alerta de vencimiento al donante de un lote
    Entonces la alerta queda registrada en la bandeja de avisos de la plataforma
    Y el envío del correo se reintenta hasta 3 veces
    Y la publicación y las reservas siguen funcionando

  # ---------- RF-DON-07: cierre y vencimiento ----------

  @RF-DON-07 @RN-05 @RN-08 @ESC-DON-30
  Escenario: El lote se cierra al cumplirse el plazo de aprovechamiento
    Dado un lote publicado con 20 unidades disponibles, plazo de aprovechamiento "2026-12-07 18:00" y fecha límite "2026-12-10"
    Cuando son las "2026-12-07 18:00"
    Entonces el lote pasa a estado "Cerrado" y conserva sus 20 unidades en el disponible sin ofrecerlas
    Y se emite el evento "LoteCerrado"

  @RF-DON-07 @RN-03 @RN-08 @ESC-DON-31
  Escenario: El lote cerrado vence al pasar la fecha límite
    Dado un lote "Cerrado" con 20 unidades disponibles y fecha límite "2026-12-10"
    Cuando pasa la fecha límite "2026-12-10"
    Entonces el lote pasa a estado "Vencido"
    Y registra 20 unidades no aprovechadas y 0 unidades disponibles
    Y se emite el evento "LoteVencido"

  @RF-DON-07 @RN-05 @ESC-DON-32
  Escenario: Un lote totalmente entregado no se cierra
    Dado un lote "Agotado" cuyas 40 unidades están todas consumidas
    Cuando se cumple su plazo de aprovechamiento
    Entonces el lote sigue en estado "Agotado"

  # ---------- RF-DON-08: retiro ----------

  @RF-DON-08 @RN-08 @ESC-DON-33
  Escenario: El donante retira un lote sin reservas activas
    Dado un lote publicado con 25 unidades disponibles y ninguna asignación "Comprometida"
    Cuando el donante titular retira el lote
    Entonces el lote pasa a estado "Retirado"
    Y registra 25 unidades no aprovechadas
    Y se emite el evento "LoteRetirado"

  @RF-DON-08 @ESC-DON-43
  Escenario: Se rechaza el retiro de un lote con reservas activas
    Dado un lote publicado con 10 unidades disponibles y una asignación "Comprometida" de 15 unidades
    Cuando el donante titular retira el lote
    Entonces el retiro se rechaza con el motivo "el lote tiene reservas activas"
    Y el lote sigue en estado "Publicado" con 10 unidades disponibles y la asignación "Comprometida"

  # ---------- RF-DON-09: extensión del plazo (Posterior) ----------

  @RF-DON-09 @RN-05 @ESC-DON-34
  Escenario: El donante extiende el plazo de un lote cerrado
    Dado un lote "Cerrado" con 20 unidades disponibles y fecha límite "2026-12-10"
    Cuando el donante extiende el plazo de aprovechamiento a "2026-12-09 18:00" con ventana de "2026-12-09 08:00" a "2026-12-09 18:00"
    Entonces el lote vuelve a estado "Publicado" con 20 unidades disponibles
    Y se emite el evento "PlazoExtendido"

  @RF-DON-09 @RN-03 @ESC-DON-35
  Escenario: No se extiende el plazo más allá de la fecha límite
    Dado un lote "Cerrado" con fecha límite "2026-12-10"
    Cuando el donante extiende el plazo de aprovechamiento a "2026-12-11 18:00"
    Entonces la extensión se rechaza
    Y el lote sigue en estado "Cerrado"

  # ---------- RF-DON-10: lotes del donante ----------

  @RF-DON-10 @ESC-DON-47
  Escenario: El donante consulta sus lotes con el estado del inventario
    Dado que "Panadería La Espiga" tiene el lote "L-20" publicado de 40 unidades con una asignación "Comprometida" de 30 unidades
    Y el lote "L-21" en borrador, rechazado con el motivo "fecha límite vencida"
    Y que otro donante tiene el lote "L-22" publicado
    Cuando el donante "Panadería La Espiga" consulta sus lotes
    Entonces ve el lote "L-20" en estado "Publicado" con 10 unidades disponibles y 30 comprometidas
    Y ve el lote "L-21" en estado "Borrador" con el motivo "fecha límite vencida"
    Y no ve el lote "L-22"

  # ---------- RF-DON-11: categorías para CUM ----------

  @RF-DON-11 @ESC-DON-52
  Escenario: CUM consulta las categorías admitidas
    Cuando CUM consulta las categorías admitidas
    Entonces recibe exactamente estas categorías:
      | código | nombre                                             | requiere cadena de frío |
      | CAT-01 | Panadería seca (sin rellenos refrigerados)         | no                      |
      | CAT-02 | Granos, cereales, harinas y pastas secas           | no                      |
      | CAT-03 | Enlatados y conservas cerradas                     | no                      |
      | CAT-04 | Frutas y hortalizas frescas a temperatura ambiente | no                      |
      | CAT-05 | Snacks y confitería empacados                      | no                      |
      | CAT-06 | Bebidas y lácteos UHT cerrados                     | no                      |

  # ---------- NFR-DON-01: desempeño ----------

  @NFR-DON-01 @RN-02 @ESC-DON-36
  Escenario: Rendimiento del catálogo bajo carga sostenida
    Dado el entorno y los datos de NFR-DON-01 con 2000 lotes publicados
    Cuando el cliente consulta el catálogo con filtros a 15 solicitudes por segundo durante 10 minutos
    Entonces el P95 es de hasta 500 ms, el P99 de hasta 1000 ms y menos del 0,5 % de las respuestas son inesperadas

  @NFR-DON-01 @RN-02 @ESC-DON-37
  Escenario: Rendimiento del compromiso de inventario con contención
    Dado el entorno de NFR-DON-01 con el 20 % de los compromisos sobre los mismos 10 lotes
    Cuando RES ejecuta 20 compromisos por segundo durante 10 minutos
    Entonces el tramo de compromiso tiene P95 de hasta 100 ms y P99 de hasta 250 ms
    Y ningún lote queda con unidades comprometidas por encima de su total

  # ---------- NFR-DON-02: disponibilidad y tolerancia a fallos ----------

  @NFR-DON-02 @RN-02 @RN-07 @ESC-DON-38
  Escenario: Recuperación ante una caída de PostgreSQL
    Dado un compromiso de inventario confirmado cuya respuesta se perdió y una interrupción de PostgreSQL de 30 segundos
    Cuando RES reintenta durante la caída y otra vez cuando la base vuelve
    Entonces durante la caída recibe 503 en hasta 2 segundos
    Y en hasta 60 segundos desde que vuelve la base recibe la asignación original, sin un compromiso duplicado

  @NFR-DON-02 @RN-02 @ESC-DON-39
  Escenario: Disponibilidad mensual del catálogo
    Dado un mes calendario completo con una sonda del catálogo por minuto
    Cuando se consolidan las sondas de ese mes
    Entonces al menos el 99,5 % de las sondas programadas tiene el resultado esperado

  @NFR-DON-02 @RN-07 @RN-08 @ESC-DON-40
  Escenario: Recuperación del proceso de alertas
    Dado que la revisión horaria de las "2026-12-02 10:00" falló
    Y que un lote cruzó el umbral de 5 días a las "2026-12-02 09:30"
    Cuando se ejecuta la revisión horaria de las "2026-12-02 11:00"
    Entonces el donante recibe exactamente 1 alerta de vencimiento para ese lote
    Y la alerta llega menos de 2 horas después de cruzar el umbral
