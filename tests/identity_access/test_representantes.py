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
from rescate.shared.errores import Conflicto, DatosInvalidos, NoAutorizado
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria


@pytest.fixture
def alta():
    almacen = AlmacenEnMemoria()
    usuarios = RepositorioIdentidadMemoria()
    for id in ("admin", "persona"):
        usuarios.usuarios[id] = Usuario(
            id, id + "@example.org", id, "hash", administrador_global=id == "admin"
        )
    repo = RepositorioOrganizacionesMemoria()
    servicio = ServicioOrganizaciones(
        lambda: UnidadDeTrabajoEnMemoria(almacen),
        usuarios,
        repo,
        lambda: datetime(2026, 12, 7, 12, tzinfo=UTC),
    )
    org = servicio.solicitar(
        "persona",
        "Sintética",
        PerfilOrganizacion.DONANTE,
        DatosOrganizacion("SINTETICA", "1", "Funza", "Contacto"),
    )
    for criterio in (Criterio.IDENTIDAD, Criterio.REPRESENTACION):
        org = servicio.agregar_evidencia(
            "admin",
            org.id,
            org.version,
            Evidencia(
                criterio.value,
                criterio,
                "ref",
                "tipo",
                "emisor",
                date(2026, 12, 1),
                "Aceptada",
                "persona" if criterio is Criterio.REPRESENTACION else None,
            ),
        )
    return servicio, usuarios, repo, org


def asignar(alta, actor="admin", ids=("IDENTIDAD", "REPRESENTACION")):
    servicio, _, _, org = alta
    return servicio.asignar_representante(actor, org.id, org.version, "persona", "Revisión", ids)


def test_rf_iam_01_esc_iam_40_alta_no_verifica_organizacion(alta):
    _, _, repo, org = alta
    nueva = asignar(alta)
    assert nueva.estado == "Pendiente" and nueva.version == org.version + 1
    assert nueva.membresias == (Membresia("persona", "DONANTE", True),)
    assert repo.altas[0]["usuario_id"] == "persona"
    assert repo.altas[0]["administrador_id"] == "admin"
    with pytest.raises(Conflicto):
        asignar(alta)


def test_rf_iam_01_esc_iam_41_sin_admin_no_asigna(alta):
    with pytest.raises(NoAutorizado):
        asignar(alta, actor="persona")


@pytest.mark.parametrize(
    "ids", [(), ("IDENTIDAD",), ("IDENTIDAD", "ajena"), ("IDENTIDAD", "IDENTIDAD")]
)
def test_rf_iam_01_esc_iam_41_requiere_dos_evidencias(alta, ids):
    with pytest.raises(DatosInvalidos):
        asignar(alta, ids=ids)


def test_admin_miembro_no_asigna(alta):
    _, _, repo, org = alta
    repo.organizaciones[org.id] = replace(org, membresias=(Membresia("admin", "DONANTE", True),))
    with pytest.raises(NoAutorizado):
        asignar(alta)


def test_representacion_de_otro_usuario_no_asigna(alta):
    _, _, repo, org = alta
    repo.organizaciones[org.id] = replace(
        org,
        evidencias=tuple(
            replace(e, usuario_representado_id="otro")
            if e.criterio is Criterio.REPRESENTACION
            else e
            for e in org.evidencias
        ),
    )
    with pytest.raises(DatosInvalidos):
        asignar(alta)


def test_fallo_auditoria_revierte_membresia_y_version(alta, monkeypatch):
    servicio, _, repo, org = alta

    def fallar(*args):
        raise RuntimeError("auditoria-inyectada")

    monkeypatch.setattr(repo, "registrar_alta", fallar)
    with pytest.raises(RuntimeError, match="auditoria-inyectada"):
        asignar(alta)
    assert repo.organizaciones[org.id] == org
