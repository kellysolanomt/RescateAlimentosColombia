"""Historia 5: alerta de vencimiento al publicar y bandeja de avisos (RF-DON-06; FR-015..017),
con la unidad de trabajo en memoria y el fake de autorización de IAM."""

from datetime import date
from decimal import Decimal

import pytest

from rescate.donations_inventory.application.consultas import ServicioAvisos
from rescate.donations_inventory.application.publicacion import (
    ServicioPublicacion,
    SolicitudDonacion,
)
from rescate.donations_inventory.domain.aviso import ALERTA_VENCIMIENTO
from rescate.donations_inventory.domain.lote import EstadoLote, VentanaRecogida
from rescate.shared.contratos.autorizacion import Actor, Perfil
from rescate.shared.errores import NoAutorizado
from rescate.shared.fakes import AutorizacionFake, OrganizacionFake

from .conftest import datos_lote, hora

D = Decimal
DONANTE = Actor("usuario-espiga", "org-espiga", Perfil.DONANTE)
OTRO_DONANTE = Actor("usuario-otro", "org-otro", Perfil.DONANTE)
ADMINISTRADOR = Actor("admin", "plataforma", Perfil.ADMINISTRADOR)
RECEPTORA = Actor("ana", "fundacion", Perfil.RECEPTORA)


def proximo(fecha: date = date(2026, 12, 4), **cambios):
    """Lote válido con la fecha límite a menos de 5 días de AHORA (2026-12-01 10:00)."""
    vispera = fecha.replace(day=fecha.day - 1).isoformat()
    return datos_lote(
        fecha_limite=fecha,
        plazo_aprovechamiento=hora(vispera + " 18:00"),
        ventana=VentanaRecogida(hora(vispera + " 08:00"), hora(vispera + " 18:00")),
        **cambios,
    )


@pytest.fixture
def pub(mem):
    return ServicioPublicacion(mem.uow, AutorizacionFake(), mem.repos, mem.reloj)


def bandeja(mem, actor, iam=None, pagina=1, tamano=20):
    servicio = ServicioAvisos(mem.uow, iam or AutorizacionFake(), mem.repos.avisos)
    return servicio.listar(actor, pagina, tamano)


def publicar(pub, *lotes, clave="pub-1", actor=DONANTE):
    return pub.publicar(actor, clave, SolicitudDonacion("Cra 10 # 5-20", "Funza", lotes))


def test_esc_don_23_alerta_inmediata_al_publicar_a_menos_de_5_dias(pub, mem):
    """ESC-DON-23 @RF-DON-06 @RN-10 @RN-08 — parte de plataforma: aviso en la bandeja del
    donante y del administrador y AlertaVencimientoEmitida (sin correo en E2)."""
    [resultado] = publicar(pub, proximo(categoria="CAT-06", tipo_fecha="vencimiento")).lotes

    assert resultado.estado is EstadoLote.PUBLICADO and resultado.alerta_vencimiento
    assert mem.lote(resultado.lote_id).alertado
    [aviso] = bandeja(mem, DONANTE).avisos
    assert (aviso.lote_id, aviso.donante_id, aviso.tipo) == (
        resultado.lote_id,
        "org-espiga",
        ALERTA_VENCIMIENTO,
    )
    assert (aviso.fecha_limite, aviso.tipo_fecha, aviso.disponible) == (
        date(2026, 12, 4),
        "vencimiento",
        D(40),
    )
    assert aviso.creado_en == mem.reloj()
    assert [a.id for a in bandeja(mem, ADMINISTRADOR).avisos] == [aviso.id]
    [evento] = mem.eventos("AlertaVencimientoEmitida")
    assert evento.datos == {
        "loteId": resultado.lote_id,
        "donanteId": "org-espiga",
        "tipoAlerta": "alertaVencimiento",
        "fechaLimite": "2026-12-04",
        "tipoFecha": "vencimiento",
        "disponible": D(40),
    }
    assert evento.actor_id == "usuario-espiga"


def test_duracion_minima_tambien_se_alerta(pub, mem):
    [resultado] = publicar(pub, proximo(tipo_fecha="duracionMinima")).lotes
    assert resultado.alerta_vencimiento


def test_fecha_estimada_a_menos_de_5_dias_no_se_alerta(pub, mem):
    [resultado] = publicar(pub, proximo(tipo_fecha="estimada")).lotes

    assert resultado.estado is EstadoLote.PUBLICADO and not resultado.alerta_vencimiento
    assert bandeja(mem, DONANTE).total == 0
    assert mem.eventos("AlertaVencimientoEmitida") == []


def test_a_mas_de_5_dias_no_hay_alerta(pub, mem):
    [resultado] = publicar(pub, datos_lote(tipo_fecha="vencimiento")).lotes  # 2026-12-10

    assert not resultado.alerta_vencimiento
    assert not mem.lote(resultado.lote_id).alertado
    assert bandeja(mem, ADMINISTRADOR).total == 0


def test_un_borrador_no_genera_alerta(pub, mem):
    [resultado] = publicar(pub, proximo(categoria="CAT-09")).lotes

    assert resultado.estado is EstadoLote.BORRADOR and not resultado.alerta_vencimiento
    assert mem.eventos("AlertaVencimientoEmitida") == []


def test_la_alerta_no_impide_publicar_y_va_por_lote(pub, mem):
    resultado = publicar(pub, proximo(), datos_lote())
    alertado, normal = resultado.lotes

    assert {alertado.estado, normal.estado} == {EstadoLote.PUBLICADO}
    assert (alertado.alerta_vencimiento, normal.alerta_vencimiento) == (True, False)
    assert len(mem.eventos("LotePublicado")) == 2
    assert len(mem.eventos("AlertaVencimientoEmitida")) == 1


def test_el_reintento_no_repite_la_alerta(pub, mem):
    primera = publicar(pub, proximo())
    segunda = publicar(pub, proximo())

    assert segunda.lotes == primera.lotes and segunda.lotes[0].alerta_vencimiento
    assert bandeja(mem, DONANTE).total == 1
    assert len(mem.eventos("AlertaVencimientoEmitida")) == 1


def test_el_donante_ve_solo_los_avisos_de_su_organizacion(pub, mem):
    publicar(pub, proximo())
    publicar(pub, proximo(), clave="pub-otro", actor=OTRO_DONANTE)

    propios = bandeja(mem, DONANTE)
    assert propios.total == 1 and propios.avisos[0].donante_id == "org-espiga"
    assert bandeja(mem, ADMINISTRADOR).total == 2


def test_la_bandeja_va_del_mas_reciente_al_mas_antiguo_y_pagina(pub, mem):
    for n in range(3):
        publicar(pub, proximo(), clave=f"pub-{n}")
        mem.reloj.avanzar(minutes=1)

    paginas = [bandeja(mem, DONANTE, pagina=n, tamano=2) for n in (1, 2)]

    creados = [a.creado_en for p in paginas for a in p.avisos]
    assert creados == sorted(creados, reverse=True) and len(creados) == 3
    assert {p.total for p in paginas} == {3}


def test_otro_perfil_no_consulta_la_bandeja(mem):
    with pytest.raises(NoAutorizado) as error:
        bandeja(mem, RECEPTORA)
    assert error.value.codigo == "perfil_incompatible"


def test_el_administrador_necesita_administrar_permitido(mem):
    iam = AutorizacionFake({"plataforma": OrganizacionFake(Perfil.DONANTE)})
    with pytest.raises(NoAutorizado) as error:
        bandeja(mem, ADMINISTRADOR, iam)
    assert error.value.codigo == "perfil_incompatible"
