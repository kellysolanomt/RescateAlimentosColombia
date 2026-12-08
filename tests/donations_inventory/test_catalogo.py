"""Catálogo de lotes elegibles (US3; RF-DON-05, FR-004, FR-005), sin base de datos."""

from datetime import date, datetime, time, timedelta
from decimal import Decimal as D

from rescate.donations_inventory.application.consultas import ServicioCatalogo
from rescate.donations_inventory.application.puertos import FiltroCatalogo
from rescate.donations_inventory.domain.lote import EstadoLote, VentanaRecogida
from rescate.donations_inventory.domain.tiempo import COLOMBIA

from .conftest import hora


def con_fecha(fecha: date) -> dict:
    """Plazo y ventana el día anterior a la fecha límite, para que el lote sea válido."""
    vispera = fecha - timedelta(days=1)
    inicio = datetime.combine(vispera, time(8), COLOMBIA)
    fin = datetime.combine(vispera, time(18), COLOMBIA)
    return {
        "fecha_limite": fecha,
        "plazo_aprovechamiento": fin,
        "ventana": VentanaRecogida(inicio, fin),
    }


def catalogo(mem, pagina=1, tamano=20, **filtro):
    servicio = ServicioCatalogo(mem.uow, mem.repos.lotes, mem.reloj)
    return servicio.consultar(FiltroCatalogo(**filtro), pagina, tamano)


def ids(resultado) -> list[str]:
    return [entrada.lote.id for entrada in resultado.lotes]


def agotar(mem, lote_id: str, cantidad: D) -> None:
    with mem.uow() as u:
        mem.inventario.comprometer(u, lote_id, "R-agota", cantidad, "k-agota")


def test_catalogo_filtrado_por_municipio_y_categoria_ordenado_por_fecha(mem):
    """ESC-DON-21 @RF-DON-05 @RN-05 @RN-10 — municipio y categoría; orden por fecha límite."""
    mem.sembrar(lote_id="L-01", cantidad=D(20), **con_fecha(date(2026, 12, 9)))
    mem.sembrar(lote_id="L-02", cantidad=D(15), **con_fecha(date(2026, 12, 4)))
    mem.sembrar(lote_id="L-03", cantidad=D(15), **con_fecha(date(2026, 12, 6)))
    agotar(mem, "L-03", D(15))
    mem.sembrar(lote_id="L-04", cantidad=D(30), municipio="Mosquera")

    resultado = catalogo(mem, municipio="Funza", categoria="CAT-01")

    assert ids(resultado) == ["L-02", "L-01"]
    assert resultado.total == 2
    assert mem.lote("L-03").estado is EstadoLote.AGOTADO


def test_catalogo_no_muestra_lotes_que_no_se_pueden_reservar(mem):
    """ESC-DON-22 @RF-DON-05 @RN-05 — en E2 no hay Cerrado, Vencido ni Retirado: se prueban
    Borrador, Agotado y un lote no vigente por la hora (el plazo nunca pasa de la fecha
    límite, así que con la fecha cumplida también se cumplió el plazo)."""
    borrador = mem.sembrar(categoria="CAT-09")
    agotado = mem.sembrar(cantidad=D(5))
    agotar(mem, agotado.id, D(5))
    no_vigente = mem.sembrar(**con_fecha(date(2026, 12, 3)))
    vigente = mem.sembrar()
    assert borrador.estado is EstadoLote.BORRADOR

    mem.reloj.ahora = hora("2026-12-04 00:00")
    resultado = catalogo(mem, municipio="Funza")

    assert ids(resultado) == [vigente.id]
    assert mem.lote(no_vigente.id).estado is EstadoLote.PUBLICADO


def test_catalogo_filtrado_por_cantidad_minima_disponible(mem):
    """ESC-DON-46 @RF-DON-05 @RN-05 — mínimo de 10 unidades disponibles."""
    mem.sembrar(lote_id="L-05", cantidad=D(8))
    mem.sembrar(lote_id="L-06", cantidad=D(25))

    resultado = catalogo(mem, municipio="Funza", disponible_minimo=D(10))

    assert ids(resultado) == ["L-06"]


def test_el_minimo_compara_el_disponible_y_no_la_cantidad_total(mem):
    lote = mem.sembrar(cantidad=D(25))
    with mem.uow() as u:
        mem.inventario.comprometer(u, lote.id, "R-1", D(20), "k-1")

    assert ids(catalogo(mem, disponible_minimo=D(10))) == []
    assert ids(catalogo(mem, disponible_minimo=D(5))) == [lote.id]


def test_catalogo_no_muestra_un_lote_con_el_plazo_cumplido_aunque_siga_publicado(mem):
    """ESC-DON-50 @RF-DON-05 @RN-05 — el estado guardado sigue Publicado; decide la hora."""
    mem.sembrar(
        lote_id="L-07",
        cantidad=D(20),
        ahora=hora("2026-12-01 07:00"),
        plazo_aprovechamiento=hora("2026-12-01 09:00"),
        ventana=VentanaRecogida(hora("2026-12-01 07:30"), hora("2026-12-01 09:00")),
    )
    assert mem.lote("L-07").estado is EstadoLote.PUBLICADO

    resultado = catalogo(mem, municipio="Funza")

    assert "L-07" not in ids(resultado)


def test_un_donante_ve_en_el_catalogo_el_lote_que_acaba_de_publicar(mem):
    """ESC-DON-51 @RF-DON-05 — el catálogo es el mismo para cualquier actor autenticado."""
    mem.sembrar(lote_id="L-08", donante_id="org-espiga", cantidad=D(40))
    mem.sembrar(lote_id="L-09", donante_id="org-otro", cantidad=D(15))

    resultado = catalogo(mem, municipio="Funza")

    assert set(ids(resultado)) == {"L-08", "L-09"}


def test_el_orden_usa_el_limite_sin_importar_el_tipo_de_fecha(mem):
    estimada = mem.sembrar(tipo_fecha="estimada", **con_fecha(date(2026, 12, 5)))
    vencimiento = mem.sembrar(tipo_fecha="vencimiento", **con_fecha(date(2026, 12, 6)))
    duracion = mem.sembrar(tipo_fecha="duracionMinima", **con_fecha(date(2026, 12, 4)))

    assert ids(catalogo(mem)) == [duracion.id, estimada.id, vencimiento.id]


def test_la_paginacion_es_estable_con_la_misma_fecha_limite(mem):
    for lote_id in ("L-c", "L-a", "L-e", "L-b", "L-d"):
        mem.sembrar(lote_id=lote_id)

    paginas = [catalogo(mem, pagina=n, tamano=2) for n in (1, 2, 3)]

    assert [ids(p) for p in paginas] == [["L-a", "L-b"], ["L-c", "L-d"], ["L-e"]]
    assert {p.total for p in paginas} == {5}


def test_el_catalogo_trae_la_direccion_de_la_donacion(mem):
    lote = mem.sembrar()

    [entrada] = catalogo(mem).lotes

    assert (entrada.lote.id, entrada.direccion) == (lote.id, "Cra 10 # 5-20")
