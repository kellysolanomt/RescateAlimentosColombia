"""Historia 2: el donante publica una donación con sus lotes y consulta los suyos.

RF-DON-01 (FR-001..003, FR-011) y RF-DON-10 (FR-019), con la unidad de trabajo en memoria y
el fake de autorización de IAM.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from rescate.donations_inventory.application.consultas import ServicioLotesDonante
from rescate.donations_inventory.application.publicacion import (
    ServicioPublicacion,
    SolicitudDonacion,
)
from rescate.donations_inventory.domain.lote import EstadoLote, VentanaRecogida
from rescate.shared.contratos.autorizacion import Actor, Perfil
from rescate.shared.errores import Conflicto, NoAutorizado, NoDisponible
from rescate.shared.fakes import AutorizacionFake, OrganizacionFake

from .conftest import datos_lote, hora

D = Decimal
DONANTE = Actor("usuario-espiga", "org-espiga", Perfil.DONANTE)


@pytest.fixture
def iam():
    return AutorizacionFake()


@pytest.fixture
def pub(mem, iam):
    return ServicioPublicacion(mem.uow, iam, mem.repos, mem.reloj)


@pytest.fixture
def propios(mem):
    return ServicioLotesDonante(mem.uow, mem.repos.lotes, mem.reloj)


def solicitud(*lotes, municipio="Funza"):
    return SolicitudDonacion("Cra 10 # 5-20", municipio, lotes or (datos_lote(),))


def publicar(pub, *lotes, clave="pub-1", actor=DONANTE):
    return pub.publicar(actor, clave, solicitud(*lotes))


def borrador_con(pub, motivo, clave="pub-1", **cambios):
    [lote] = publicar(pub, datos_lote(**cambios), clave=clave).lotes
    assert lote.estado is EstadoLote.BORRADOR
    assert motivo in lote.motivos
    return lote


def test_esc_don_01_se_publica_un_lote_valido(pub, mem):
    """ESC-DON-01 @RF-DON-01 @RN-03 @RN-05 @RN-12 — Publicado y LotePublicado (T1)."""
    resultado = publicar(pub)
    assert resultado.nueva
    assert resultado.publicada_en == mem.reloj()
    [lote] = resultado.lotes
    assert (lote.estado, lote.motivos, lote.alerta_vencimiento) == (
        EstadoLote.PUBLICADO,
        (),
        False,
    )
    guardado = mem.lote(lote.lote_id)
    assert guardado.disponible == 40
    assert guardado.conservacion == "lugar fresco y seco"  # declarado, no certificado
    assert guardado.declaracion.aceptada_por == "usuario-espiga"
    [evento] = mem.eventos("LotePublicado")
    assert evento.actor_id == "usuario-espiga"
    assert dict(evento.datos) == {
        "loteId": lote.lote_id,
        "donacionId": resultado.donacion_id,
        "donanteId": "org-espiga",
        "categoria": "CAT-01",
        "unidad": "unidad",
        "cantidad": D(40),
        "plazoAprovechamiento": hora("2026-12-08 18:00"),
        "fechaLimite": "2026-12-10",
        "tipoFecha": "duracionMinima",
        "municipio": "Funza",
        "pesoUnitarioKg": D("0.5"),
    }


def test_esc_don_02_fecha_de_vencimiento_pasada(pub, mem):
    """ESC-DON-02 @RF-DON-01 @RN-03 — rechazo por fecha límite vencida (I-LOT-1)."""
    borrador_con(
        pub,
        "fecha_limite_vencida",
        categoria="CAT-06",
        fecha_limite=date(2026, 11, 30),
        tipo_fecha="vencimiento",
    )
    assert mem.eventos("LotePublicado") == []


def test_esc_don_03_fecha_de_duracion_minima_pasada(pub):
    """ESC-DON-03 @RF-DON-01 @RN-03 — rechazo por fecha límite vencida (I-LOT-1)."""
    borrador_con(pub, "fecha_limite_vencida", categoria="CAT-02", fecha_limite=date(2026, 11, 28))


def test_esc_don_04_categoria_no_admitida(pub):
    """ESC-DON-04 @RF-DON-01 @RN-03 — rechazo por categoría (I-LOT-2)."""
    borrador_con(
        pub, "categoria_no_admitida", alimento="queso fresco", categoria="Lácteos refrigerados"
    )


def test_esc_don_05_plazo_posterior_a_la_fecha_limite(pub):
    """ESC-DON-05 @RF-DON-01 @RN-05 — rechazo por plazo posterior (I-LOT-3)."""
    borrador_con(
        pub,
        "plazo_posterior_a_fecha_limite",
        plazo_aprovechamiento=hora("2026-12-12 18:00"),
        ventana=VentanaRecogida(hora("2026-12-12 08:00"), hora("2026-12-12 18:00")),
    )


def test_esc_don_06_sin_declaracion_de_aptitud(pub):
    """ESC-DON-06 @RF-DON-01 @RN-12 — rechazo sin declaración (I-LOT-11)."""
    borrador_con(pub, "declaracion_requerida", declaracion_aptitud=False)


def test_esc_don_07_se_publica_sin_prevalidacion_de_cum(mem, iam):
    """ESC-DON-07 @RF-DON-01 @RN-09 — publicar no depende de CUM (I-LOT-12)."""
    # El servicio no recibe ningún puerto de CUM: no puede esperarlo ni exigirlo.
    servicio = ServicioPublicacion(mem.uow, iam, mem.repos, mem.reloj)
    [lote] = publicar(servicio).lotes
    assert lote.estado is EstadoLote.PUBLICADO
    assert {e.tipo for e in mem.eventos()} == {"LotePublicado"}


def test_esc_don_44_ventana_que_termina_despues_del_plazo(pub, mem):
    """ESC-DON-44 @RF-DON-01 @RN-05 — rechazo sin recortar la ventana (I-LOT-4)."""
    ventana = VentanaRecogida(hora("2026-12-08 08:00"), hora("2026-12-08 20:00"))
    lote = borrador_con(
        pub,
        "ventana_invalida",
        categoria="CAT-02",
        fecha_limite=date(2026, 12, 20),
        ventana=ventana,
    )
    assert mem.lote(lote.lote_id).ventana.fin == hora("2026-12-08 20:00")
    borrador_con(
        pub,
        "ventana_invalida",
        clave="pub-2",
        ventana=VentanaRecogida(hora("2026-12-08 10:00"), hora("2026-12-08 09:00")),
    )


def test_esc_don_45_unidad_no_admitida(pub):
    """ESC-DON-45 @RF-DON-01 — «kilos» queda en Borrador; «kg» se publica."""
    borrador_con(pub, "unidad_no_admitida", alimento="arroz", cantidad=D(30), unidad="kilos")
    [lote] = publicar(pub, datos_lote(unidad="kg"), clave="pub-2").lotes
    assert lote.estado is EstadoLote.PUBLICADO


def test_esc_don_48_publicacion_lote_por_lote(pub, mem):
    """ESC-DON-48 @RF-DON-01 @RN-03 — se publican los válidos y el inválido queda en Borrador."""
    base = datos_lote(categoria="CAT-02", tipo_fecha="duracionMinima")
    resultado = publicar(
        pub,
        replace(base, fecha_limite=date(2026, 12, 20)),
        replace(base, fecha_limite=date(2026, 11, 29)),
        replace(base, fecha_limite=date(2026, 12, 22)),
    )
    estados = [lote.estado for lote in resultado.lotes]
    assert estados == [EstadoLote.PUBLICADO, EstadoLote.BORRADOR, EstadoLote.PUBLICADO]
    assert resultado.lotes[0].motivos == resultado.lotes[2].motivos == ()
    # Con la fecha límite pasada, el plazo también la supera: se informan todos los motivos.
    assert "fecha_limite_vencida" in resultado.lotes[1].motivos
    publicados = {e.datos["loteId"] for e in mem.eventos("LotePublicado")}
    assert publicados == {resultado.lotes[0].lote_id, resultado.lotes[2].lote_id}
    assert resultado.publicada_en is not None


def test_todos_los_lotes_invalidos_dejan_la_donacion_sin_publicar(pub, mem):
    resultado = publicar(pub, datos_lote(unidad="kilos"), datos_lote(categoria="X"))
    assert resultado.publicada_en is None
    assert all(lote.estado is EstadoLote.BORRADOR for lote in resultado.lotes)
    assert mem.eventos() == []


def test_esc_don_49_iam_no_autoriza_a_publicar(mem):
    """ESC-DON-49 @RF-DON-01 — se niega sin crear nada (I-DON-2)."""
    iam = AutorizacionFake({"org-espiga": OrganizacionFake(Perfil.DONANTE, estado="SUSPENDIDA")})
    servicio = ServicioPublicacion(mem.uow, iam, mem.repos, mem.reloj)
    with pytest.raises(NoAutorizado) as error:
        publicar(servicio)
    assert error.value.codigo == "organizacion_no_verificada"
    receptora = Actor("ana", "fundacion", Perfil.RECEPTORA)
    with pytest.raises(NoAutorizado, match="habilitado"):
        publicar(
            ServicioPublicacion(mem.uow, AutorizacionFake(), mem.repos, mem.reloj), actor=receptora
        )
    with mem.uow() as u:
        assert mem.repos.lotes.listar_por_donante(u, "org-espiga", 0, 50) == ([], 0)
    assert mem.eventos() == []


def test_iam_no_disponible_da_503_sin_crear_nada(pub, iam, mem):
    iam.disponible = False
    with pytest.raises(NoDisponible) as error:
        publicar(pub)
    assert error.value.codigo == "autorizacion_no_disponible"
    assert mem.eventos() == []


def test_esc_don_53_plazo_ya_cumplido_al_publicar(pub, mem):
    """ESC-DON-53 @RF-DON-01 @RN-05 — rechazo por plazo vencido (I-LOT-3)."""
    mem.reloj.ahora = hora("2026-12-06 15:00")
    borrador_con(
        pub,
        "plazo_vencido",
        categoria="CAT-02",
        fecha_limite=date(2026, 12, 20),
        plazo_aprovechamiento=hora("2026-12-06 12:00"),
        ventana=VentanaRecogida(hora("2026-12-06 08:00"), hora("2026-12-06 12:00")),
    )


# --- Idempotencia de la publicación (research R3, PL-DON-19) ------------------------------


def test_reintento_con_la_misma_clave_y_el_mismo_cuerpo_devuelve_la_original(pub, mem):
    primera = publicar(pub)
    segunda = publicar(pub)
    assert not segunda.nueva
    assert (segunda.donacion_id, segunda.lotes) == (primera.donacion_id, primera.lotes)
    assert len(mem.eventos("LotePublicado")) == 1


def test_la_misma_clave_con_otro_cuerpo_es_conflicto(pub, mem):
    publicar(pub)
    with pytest.raises(Conflicto) as error:
        publicar(pub, datos_lote(cantidad=D(41)))
    assert error.value.codigo == "clave_idempotencia_reutilizada"
    assert len(mem.eventos("LotePublicado")) == 1


def test_la_clave_se_acota_a_la_organizacion(pub):
    otra = Actor("u2", "org-otra", Perfil.DONANTE)
    primera = publicar(pub)
    segunda = publicar(pub, actor=otra)
    assert segunda.nueva and segunda.donacion_id != primera.donacion_id


def test_el_reintento_devuelve_el_estado_actual_de_los_lotes(pub, mem):
    primera = publicar(pub)
    with mem.uow() as u:
        mem.inventario.comprometer(u, primera.lotes[0].lote_id, "R-01", D(40), "k")
    [lote] = publicar(pub).lotes
    assert lote.estado is EstadoLote.AGOTADO


# --- Mis lotes (RF-DON-10) ---------------------------------------------------------------


def test_esc_don_47_el_donante_consulta_sus_lotes(pub, propios, mem):
    """ESC-DON-47 @RF-DON-10 — estados, cantidades y motivo; no ve lotes ajenos."""
    [l20] = publicar(pub, clave="a").lotes
    with mem.uow() as u:
        mem.inventario.comprometer(u, l20.lote_id, "R-01", D(30), "k-01")
    mem.reloj.avanzar(minutes=1)
    [l21] = publicar(pub, datos_lote(fecha_limite=date(2026, 11, 29)), clave="b").lotes
    otro = Actor("u-otro", "org-otra", Perfil.DONANTE)
    [l22] = publicar(pub, clave="c", actor=otro).lotes

    pagina = propios.listar(DONANTE, 1, 20)
    assert pagina.total == 2
    assert [lote.id for lote in pagina.lotes] == [l21.lote_id, l20.lote_id]  # recientes primero
    veinte = pagina.lotes[1]
    assert (veinte.estado, veinte.disponible, veinte.comprometida) == (
        EstadoLote.PUBLICADO,
        10,
        30,
    )
    assert veinte.vigente(pagina.ahora)
    veintiuno = pagina.lotes[0]
    assert veintiuno.estado is EstadoLote.BORRADOR
    assert "fecha_limite_vencida" in veintiuno.motivos
    assert l22.lote_id not in {lote.id for lote in pagina.lotes}


def test_mis_lotes_exige_perfil_donante_y_pagina(pub, propios):
    for clave in ("a", "b", "c"):
        publicar(pub, clave=clave)
    assert [len(propios.listar(DONANTE, n, 2).lotes) for n in (1, 2)] == [2, 1]
    with pytest.raises(NoAutorizado) as error:
        propios.listar(Actor("ana", "fundacion", Perfil.RECEPTORA), 1, 20)
    assert error.value.codigo == "perfil_incompatible"
