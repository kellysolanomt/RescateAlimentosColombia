from dataclasses import replace
from datetime import UTC, date, datetime

import pytest

from rescate.identity_access.adapters.persistence.memoria import RepositorioIdentidadMemoria
from rescate.identity_access.adapters.persistence.organizaciones_memoria import (
    RepositorioOrganizacionesMemoria,
)
from rescate.identity_access.application.organizaciones import ServicioOrganizaciones
from rescate.identity_access.domain.identidad import Usuario
from rescate.identity_access.domain.organizaciones import (
    Criterio,
    DatosOrganizacion,
    Evidencia,
    Membresia,
    PerfilOrganizacion,
)
from rescate.shared.errores import Conflicto, DatosInvalidos, NoAutorizado, NoEncontrado
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria


@pytest.fixture
def expedientes():
    almacen = AlmacenEnMemoria()
    identidades = RepositorioIdentidadMemoria()
    for id in ("admin", "persona", "ajena"):
        identidades.usuarios[id] = Usuario(
            id, f"{id}@example.org", id, "hash", administrador_global=id == "admin"
        )
    repo = RepositorioOrganizacionesMemoria()
    servicio = ServicioOrganizaciones(
        lambda: UnidadDeTrabajoEnMemoria(almacen),
        identidades,
        repo,
        lambda: datetime(2026, 12, 6, 22, tzinfo=UTC),
    )
    return servicio, repo, identidades, almacen


def solicitar(servicio, identificacion="sintetica-1"):
    return servicio.solicitar(
        "persona",
        "Fundación sintética",
        PerfilOrganizacion.RECEPTORA,
        DatosOrganizacion("SINTETICA", identificacion, "Funza", "Contacto sintético"),
    )


def agregar_criterios(servicio, org):
    ids = []
    for criterio in (Criterio.ESAL, Criterio.OBJETO_SOCIAL, Criterio.LOGISTICA):
        evidencia = Evidencia(
            criterio.value,
            criterio,
            "referencia-sintetica",
            "Tipo sintético",
            "Emisor sintético",
            date(2026, 12, 1),
            "Aceptada",
        )
        org = servicio.agregar_evidencia("admin", org.id, org.version, evidencia)
        ids.append(evidencia.id)
    return org, tuple(ids)


def test_rf_iam_01_esc_iam_01_04_solicitud_no_concede_membresia(expedientes):
    servicio, repo, _, _ = expedientes
    org = solicitar(servicio)
    assert org.estado == "Pendiente" and not org.membresias
    with pytest.raises(NoEncontrado):
        servicio.consultar("persona", org.id)
    with pytest.raises(Conflicto):
        solicitar(servicio)
    assert len(repo.organizaciones) == 1


def test_rf_iam_04_decision_estado_y_evento_atomicos(expedientes):
    servicio, repo, _, almacen = expedientes
    org, ids = agregar_criterios(servicio, solicitar(servicio))
    nueva, decision = servicio.decidir(
        "admin", org.id, org.version, True, "Revisión sintética", ids
    )
    assert repo.organizaciones[org.id].estado == "Verificada"
    assert repo.decisiones[decision.id] == decision
    evento = almacen.outbox[0].evento
    assert evento.id_evento == decision.id
    assert evento.tipo == "OrganizacionVerificada"
    assert evento.datos["versionOrganizacion"] == nueva.version
    assert evento.actor_id == "admin"


def test_rf_iam_05_esc_iam_22_fallo_outbox_revierte_todo(expedientes, monkeypatch):
    servicio, repo, _, almacen = expedientes
    org, ids = agregar_criterios(servicio, solicitar(servicio))

    def fallar(*_):
        raise RuntimeError("outbox-inyectado")

    monkeypatch.setattr(UnidadDeTrabajoEnMemoria, "registrar_evento", fallar)
    with pytest.raises(RuntimeError, match="outbox-inyectado"):
        servicio.decidir("admin", org.id, org.version, True, "Revisión", ids)
    assert repo.organizaciones[org.id].estado == "Pendiente"
    assert not repo.decisiones and not almacen.outbox


def test_rf_iam_04_esc_iam_18_no_confia_en_admin_cliente(expedientes):
    servicio, _, identidades, _ = expedientes
    org = solicitar(servicio)
    with pytest.raises(NoAutorizado):
        servicio.decidir("persona", org.id, org.version, False, "Motivo", ())
    identidades.usuarios["admin"] = replace(
        identidades.usuarios["admin"], administrador_global=False
    )
    with pytest.raises(NoAutorizado):
        servicio.decidir("admin", org.id, org.version, False, "Motivo", ())


def test_rf_iam_04_esc_iam_27_28_reenvio_miembro_sin_autoaprobar(expedientes):
    servicio, repo, _, almacen = expedientes
    org = solicitar(servicio)
    repo.organizaciones[org.id] = replace(
        org, membresias=(Membresia("persona", "Receptora", True),)
    )
    rechazada, _ = servicio.decidir("admin", org.id, 1, False, "Corregir", ())
    corregida = servicio.corregir(
        "persona", org.id, rechazada.version, "Fundación corregida", "Madrid", "Otro contacto"
    )
    reenviada = servicio.reenviar("persona", org.id, corregida.version)
    assert reenviada.estado == "Pendiente"
    assert [e.evento.tipo for e in almacen.outbox] == ["OrganizacionRechazada"]
    assert repo.movimientos[-1]["tipo"] == "OrganizacionReenviada"


def test_miembro_no_se_acepta_evidencia_a_si_mismo(expedientes):
    servicio, repo, _, _ = expedientes
    org = solicitar(servicio)
    repo.organizaciones[org.id] = replace(
        org, membresias=(Membresia("persona", "Receptora", True),)
    )
    prueba = Evidencia("doc", Criterio.ESAL, "ref", "tipo", "emisor", date(2026, 12, 1), "Aceptada")
    with pytest.raises(NoAutorizado):
        servicio.agregar_evidencia("persona", org.id, 1, prueba)


def test_admin_miembro_no_revisa_su_propia_evidencia(expedientes):
    servicio, repo, _, _ = expedientes
    org = solicitar(servicio)
    repo.organizaciones[org.id] = replace(org, membresias=(Membresia("admin", "Receptora", True),))
    prueba = Evidencia("doc", Criterio.ESAL, "ref", "tipo", "emisor", date(2026, 12, 1), "Aceptada")
    with pytest.raises(NoAutorizado, match="conflicto_interes"):
        servicio.agregar_evidencia("admin", org.id, 1, prueba)


def test_rf_iam_04_solicitante_admin_no_revisa_ni_decide(expedientes):
    servicio, repo, _, _ = expedientes
    org = servicio.solicitar(
        "admin",
        "Solicitud propia",
        PerfilOrganizacion.RECEPTORA,
        DatosOrganizacion("SINTETICA", "solicitud-propia", "Funza", "Contacto"),
    )
    assert not org.membresias
    prueba = Evidencia("doc", Criterio.ESAL, "ref", "tipo", "emisor", date(2026, 12, 1), "Aceptada")
    with pytest.raises(NoAutorizado, match="conflicto_interes"):
        servicio.agregar_evidencia("admin", org.id, 1, prueba)
    with pytest.raises(NoAutorizado, match="conflicto_interes"):
        servicio.decidir("admin", org.id, 1, False, "Revisión propia", ())
    assert repo.organizaciones[org.id] == org


def test_referencia_a_usuario_inexistente_no_llega_a_fk_sql(expedientes):
    servicio, _, _, _ = expedientes
    org = solicitar(servicio)
    prueba = Evidencia(
        "doc",
        Criterio.REPRESENTACION,
        "ref",
        "tipo",
        "emisor",
        date(2026, 12, 1),
        "Aceptada",
        usuario_representado_id="inexistente",
    )
    with pytest.raises(DatosInvalidos, match="referencia_evidencia_invalida"):
        servicio.agregar_evidencia("admin", org.id, 1, prueba)
