"""Escenarios de E1 ejecutados con pytest-bdd (fase 10 de tasks.md; research R6).

Subconjunto de RF-DON-01 a RF-DON-04 sobre la aplicación de DON en memoria: ServicioPublicacion
y ServicioInventario con los repositorios de `tests/donations_inventory/conftest.py`, el fake de
autorización de IAM y la hora de los «Antecedentes». Sin SQL ni otros contextos. El resto del
alcance sigue en las pruebas con docstring y `test_trazabilidad.py`.
"""

import unicodedata
from dataclasses import replace
from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest
from pytest_bdd import given, parsers, scenario, then, when

from rescate.donations_inventory.application.consultas import ServicioCatalogo
from rescate.donations_inventory.application.publicacion import (
    ServicioPublicacion,
    SolicitudDonacion,
)
from rescate.donations_inventory.application.puertos import FiltroCatalogo
from rescate.donations_inventory.domain.categorias import CODIGOS
from rescate.donations_inventory.domain.lote import (
    EstadoAsignacion,
    EstadoLote,
    VentanaRecogida,
)
from rescate.shared.contratos.autorizacion import Actor, Perfil
from rescate.shared.errores import Conflicto, ErrorNegocio
from rescate.shared.fakes import AutorizacionFake, OrganizacionFake

from ..conftest import datos_lote, hora

FEATURE = "../../../docs/specs/donations-inventory/scenarios.feature"

D = Decimal


@scenario(FEATURE, "Se publica un lote válido")
def test_esc_don_01():
    pass


@scenario(
    FEATURE,
    "Se publican los lotes válidos de una donación y el que tiene la fecha límite pasada "
    "queda en borrador",
)
def test_esc_don_48():
    pass


@scenario(FEATURE, "Compromiso parcial de un lote")
def test_esc_don_08():
    pass


@scenario(FEATURE, "Reutilización de la clave con otra cantidad")
def test_esc_don_13():
    pass


@scenario(FEATURE, "Se libera una asignación de un lote agotado que sigue vigente")
def test_esc_don_14():
    pass


@scenario(FEATURE, "Se consume una asignación al registrar la recogida completa")
def test_esc_don_18():
    pass


def codigo(texto: str) -> str:
    """«fecha límite vencida» -> «fecha_limite_vencida», el código estable del dominio."""
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sin_tildes.replace(" ", "_")


@pytest.fixture
def mundo(mem):
    ids: list[str] = []  # IDs de los lotes del escenario, en el orden en que se publican
    return dict(
        mem=mem,
        ids=ids,
        generar_id=lambda: ids.pop(0) if ids else str(uuid4()),
        organizaciones={},
        datos={},
        lotes=[],
        error=None,
    )


def _asignacion(mundo):
    with mundo["mem"].uow() as u:
        return mundo["mem"].repos.lotes.obtener_asignacion_para_actualizar(
            u, mundo["asignacion"].asignacion_id
        )


def _comprometer(mundo, cantidad: int, reserva: str, clave: str):
    mem = mundo["mem"]
    with mem.uow() as u:
        return mem.inventario.comprometer(u, mundo["lote_id"], reserva, D(cantidad), clave)


# --- Antecedentes -------------------------------------------------------------------


@given(parsers.parse('que la fecha y hora actual es "{instante}"'))
def fecha_actual(mundo, instante):
    mundo["mem"].reloj.ahora = hora(instante)


@given(
    parsers.parse(
        'que existe el donante "{nombre}" con punto de recogida en el municipio "{municipio}"'
    )
)
def donante(mundo, nombre, municipio):
    mundo["donante"] = Actor("usuario-espiga", "org-espiga", Perfil.DONANTE)
    mundo["nombre_donante"] = nombre
    mundo["municipio"] = municipio
    mundo["organizaciones"]["org-espiga"] = OrganizacionFake(Perfil.DONANTE)


@given(
    parsers.parse(
        'que existe la organización receptora verificada "{nombre}" del municipio "{municipio}"'
    )
)
def receptora(mundo, nombre, municipio):
    mundo["organizaciones"]["org-pan-compartido"] = OrganizacionFake(Perfil.RECEPTORA)


@given("que las categorías admitidas son CAT-01 a CAT-06")
def categorias_admitidas():
    assert CODIGOS == {f"CAT-0{n}" for n in range(1, 7)}


# --- RF-DON-01: publicar --------------------------------------------------------------


@given(
    parsers.parse(
        'un lote en borrador de {cantidad:d} unidades de "{alimento}" de la categoría "{categoria}"'
    )
)
def lote_en_borrador(mundo, cantidad, alimento, categoria):
    mundo["datos"].update(
        cantidad=D(cantidad), unidad="unidad", alimento=alimento, categoria=categoria
    )


@given(parsers.parse('con fecha límite "{fecha}" de tipo "{tipo}"'))
def con_fecha_limite(mundo, fecha, tipo):
    mundo["datos"].update(fecha_limite=date.fromisoformat(fecha), tipo_fecha=tipo)


@given(
    parsers.parse(
        'con plazo de aprovechamiento "{plazo}" y ventana de recogida de "{inicio}" a "{fin}"'
    )
)
def con_plazo_y_ventana(mundo, plazo, inicio, fin):
    mundo["datos"].update(
        plazo_aprovechamiento=hora(plazo), ventana=VentanaRecogida(hora(inicio), hora(fin))
    )


@given("con la declaración de aptitud para consumo humano aceptada por el donante")
def con_declaracion(mundo):
    mundo["datos"]["declaracion_aptitud"] = True
    mundo["lotes"] = [datos_lote(**mundo["datos"])]


@given(
    parsers.parse(
        'una donación de "{nombre}" con tres lotes en borrador de la categoría "{categoria}":'
    )
)
def donacion_con_lotes(mundo, nombre, categoria, datatable):
    assert nombre == mundo["nombre_donante"]
    encabezado, *filas = datatable
    assert encabezado == ["lote", "fecha límite", "tipo de fecha"]
    assert len(filas) == 3
    mundo["ids"].extend(["D-01", *(fila[0] for fila in filas)])  # donación y luego cada lote
    mundo["lotes"] = [
        datos_lote(categoria=categoria, fecha_limite=date.fromisoformat(fecha), tipo_fecha=tipo)
        for _, fecha, tipo in filas
    ]


@given("que los tres lotes tienen los demás datos válidos y la declaración de aptitud aceptada")
def demas_datos_validos(mundo):
    mundo["lotes"] = [replace(datos, declaracion_aptitud=True) for datos in mundo["lotes"]]


@when("el donante publica el lote")
@when("el donante publica la donación")
def publicar(mundo):
    mem = mundo["mem"]
    servicio = ServicioPublicacion(
        mem.uow,
        AutorizacionFake(mundo["organizaciones"], mem.reloj),
        mem.repos,
        mem.reloj,
        mundo["generar_id"],
    )
    solicitud = SolicitudDonacion("Cra 10 # 5-20", mundo["municipio"], tuple(mundo["lotes"]))
    mundo["resultado"] = servicio.publicar(mundo["donante"], "pub-1", solicitud)
    mundo["lote_id"] = mundo["resultado"].lotes[0].lote_id


@then(
    parsers.parse(
        'los lotes "{uno}" y "{otro}" quedan en estado "{estado}" '
        'y se emite un evento "{tipo}" por cada uno'
    )
)
def lotes_publicados(mundo, uno, otro, estado, tipo):
    for lote_id in (uno, otro):
        assert mundo["mem"].lote(lote_id).estado == EstadoLote(estado)
    emitidos = [evento.datos["loteId"] for evento in mundo["mem"].eventos(tipo)]
    assert sorted(emitidos) == sorted([uno, otro])


@then(parsers.parse('el lote "{lote_id}" sigue en estado "{estado}" con el motivo "{motivo}"'))
def lote_en_borrador_con_motivo(mundo, lote_id, estado, motivo):
    guardado = mundo["mem"].lote(lote_id)
    assert guardado.estado == EstadoLote(estado)
    assert codigo(motivo) in guardado.motivos


@then(parsers.parse('el lote "{lote_id}" no aparece en el catálogo'))
def fuera_del_catalogo(mundo, lote_id):
    mem = mundo["mem"]
    pagina = ServicioCatalogo(mem.uow, mem.repos.lotes, mem.reloj).consultar(
        FiltroCatalogo(), 1, 50
    )
    en_catalogo = {entrada.lote.id for entrada in pagina.lotes}
    assert en_catalogo, "el catálogo está vacío: la prueba no distinguiría nada"
    assert lote_id not in en_catalogo


@then(
    parsers.parse(
        'la respuesta informa "{uno}" y "{otro}" como "{estado}" '
        'y "{tercero}" como "{estado_tercero}" con el motivo "{motivo}"'
    )
)
def respuesta_por_lote(mundo, uno, otro, estado, tercero, estado_tercero, motivo):
    por_lote = {lote.lote_id: lote for lote in mundo["resultado"].lotes}
    assert set(por_lote) == {uno, otro, tercero}
    for lote_id in (uno, otro):
        assert (por_lote[lote_id].estado, por_lote[lote_id].motivos) == (EstadoLote(estado), ())
    assert por_lote[tercero].estado == EstadoLote(estado_tercero)
    assert codigo(motivo) in por_lote[tercero].motivos


@then(
    "las condiciones de conservación se muestran como declaradas por el donante, "
    "no como certificadas"
)
def conservacion_declarada(mundo):
    guardado = mundo["mem"].lote(mundo["lote_id"])
    assert guardado.conservacion == mundo["lotes"][0].conservacion
    assert guardado.declaracion.aceptada_por == mundo["donante"].usuario_id
    # La plataforma no certifica (RN-12): ni el lote ni la respuesta tienen un campo así.
    assert not any("certific" in campo for campo in vars(guardado))
    assert not any("certific" in campo for campo in vars(mundo["resultado"].lotes[0]))


# --- RF-DON-02 a RF-DON-04: inventario ------------------------------------------------


@given(parsers.parse("un lote publicado y elegible con {cantidad:d} unidades disponibles"))
def lote_publicado(mundo, cantidad):
    mem = mundo["mem"]
    lote = mem.sembrar(cantidad=D(cantidad), municipio=mundo["municipio"])
    assert lote.estado is EstadoLote.PUBLICADO and lote.elegible(mem.reloj())
    assert lote.disponible == cantidad
    mundo["lote_id"] = lote.id


@given(
    parsers.parse(
        'que RES comprometió {cantidad:d} de {total:d} unidades para la reserva "{reserva}" '
        'con la clave "{clave}"'
    )
)
def ya_comprometido(mundo, cantidad, total, reserva, clave):
    lote_publicado(mundo, total)
    mundo["asignacion"] = _comprometer(mundo, cantidad, reserva, clave)


@given(
    parsers.parse(
        'un lote "{estado_lote}" y vigente con una asignación "{estado_asignacion}" '
        "de {cantidad:d} unidades"
    )
)
def lote_agotado(mundo, estado_lote, estado_asignacion, cantidad):
    lote_publicado(mundo, cantidad)
    mundo["asignacion"] = _comprometer(mundo, cantidad, "R-01", "k-01")
    lote = mundo["mem"].lote(mundo["lote_id"])
    assert lote.estado == EstadoLote(estado_lote)
    assert lote.vigente(mundo["mem"].reloj())
    assert _asignacion(mundo).estado == EstadoAsignacion(estado_asignacion)


@given(parsers.parse('una asignación "{estado}" de {cantidad:d} unidades'))
def asignacion_comprometida(mundo, estado, cantidad):
    lote_publicado(mundo, 40)
    mundo["asignacion"] = _comprometer(mundo, cantidad, "R-01", "k-01")
    assert _asignacion(mundo).estado == EstadoAsignacion(estado)


@when(
    parsers.parse(
        'RES compromete {cantidad:d} unidades para la reserva "{reserva}" con la clave "{clave}"'
    )
)
@when(parsers.parse('RES compromete {cantidad:d} unidades para "{reserva}" con la clave "{clave}"'))
def comprometer(mundo, cantidad, reserva, clave):
    try:
        mundo["asignacion"] = _comprometer(mundo, cantidad, reserva, clave)
    except ErrorNegocio as error:
        mundo["error"] = error


@when("RES libera esa asignación porque la reserva expiró")
def liberar(mundo):
    mem = mundo["mem"]
    with mem.uow() as u:
        mundo["liberacion"] = mem.inventario.liberar(u, mundo["asignacion"].asignacion_id)


@when(parsers.parse("RES consume la asignación con {cantidad:d} unidades entregadas"))
def consumir(mundo, cantidad):
    mem = mundo["mem"]
    with mem.uow() as u:
        mundo["consumo"] = mem.inventario.consumir(
            u, mundo["asignacion"].asignacion_id, D(cantidad)
        )


@then(
    parsers.parse(
        'se crea una asignación "{estado}" de {cantidad:d} unidades con referencia estable'
    )
)
def asignacion_creada(mundo, estado, cantidad):
    assert mundo["error"] is None
    creada = mundo["asignacion"]
    guardada = _asignacion(mundo)
    assert (guardada.estado, guardada.cantidad) == (EstadoAsignacion(estado), cantidad)
    assert creada.asignacion_id and creada.cantidad == cantidad
    # La referencia es estable: la misma reserva y clave llevan a la misma asignación.
    with mundo["mem"].uow() as u:
        por_clave = mundo["mem"].repos.lotes.buscar_asignacion_por_clave(
            u, creada.reserva_id, guardada.clave_idempotencia
        )
    assert por_clave.id == creada.asignacion_id


@then(parsers.parse('el lote queda en estado "{estado}" con {cantidad:d} unidades disponibles'))
@then(parsers.parse('el lote vuelve a estado "{estado}" con {cantidad:d} unidades disponibles'))
def lote_con_disponible(mundo, estado, cantidad):
    lote = mundo["mem"].lote(mundo["lote_id"])
    assert (lote.estado, lote.disponible) == (EstadoLote(estado), cantidad)


@then(parsers.parse("el lote sigue con {cantidad:d} unidades disponibles"))
def lote_sigue_con(mundo, cantidad):
    assert mundo["mem"].lote(mundo["lote_id"]).disponible == cantidad


@then("el compromiso se rechaza como conflicto")
def rechazo_por_conflicto(mundo):
    assert isinstance(mundo["error"], Conflicto)
    assert mundo["error"].codigo == "clave_idempotencia_reutilizada"
    assert len(mundo["mem"].eventos("InventarioComprometido")) == 1  # solo el de los Dado


@then(parsers.parse('la asignación queda "{estado}"'))
def asignacion_en_estado(mundo, estado):
    assert _asignacion(mundo).estado == EstadoAsignacion(estado)


@then(parsers.parse('la asignación queda "{estado}" con {cantidad:d} unidades consumidas'))
def asignacion_consumida(mundo, estado, cantidad):
    guardada = _asignacion(mundo)
    assert (guardada.estado, guardada.cantidad_entregada) == (EstadoAsignacion(estado), cantidad)
    assert mundo["consumo"].cantidad_entregada == cantidad


@then(parsers.parse('se emite el evento "{tipo}"'))
def evento_emitido(mundo, tipo):
    [evento] = mundo["mem"].eventos(tipo)
    assert (evento.contexto, evento.agregado_id) == ("DON", mundo["lote_id"])


@then(parsers.parse('se emite el evento "{tipo}" indicando que la cantidad volvió al disponible'))
def evento_liberado(mundo, tipo):
    [evento] = mundo["mem"].eventos(tipo)
    assert evento.agregado_id == mundo["lote_id"]
    assert evento.datos["volvioAlDisponible"] is True
    assert mundo["liberacion"].volvio_al_disponible
