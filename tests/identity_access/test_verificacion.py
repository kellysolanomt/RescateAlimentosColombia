from datetime import UTC, date, datetime

import pytest

from rescate.identity_access.domain.identidad import Usuario
from rescate.identity_access.domain.organizaciones import (
    Criterio,
    Evidencia,
    Membresia,
    Organizacion,
    PerfilOrganizacion,
)
from rescate.shared.errores import Conflicto, DatosInvalidos, NoAutorizado

ADMIN = Usuario("admin", "admin@example.org", "Administradora", "hash", administrador_global=True)
PERSONA = Usuario("persona", "persona@example.org", "Persona", "hash")
AHORA = datetime(2026, 12, 6, 22, tzinfo=UTC)


def evidencia(criterio, **cambios):
    datos = dict(
        id=criterio.value,
        criterio=criterio,
        referencia="ref-sintetica",
        tipo="documento-sintetico",
        emisor="Emisor sintético",
        fecha_emision=date(2026, 12, 1),
        resultado="Aceptada",
        usuario_representado_id="persona" if criterio is Criterio.REPRESENTACION else None,
    )
    return Evidencia(**(datos | cambios))


def organizacion(perfil=PerfilOrganizacion.RECEPTORA, evidencias=None, miembros=None):
    criterios = (
        (Criterio.ESAL, Criterio.OBJETO_SOCIAL, Criterio.LOGISTICA)
        if (perfil is PerfilOrganizacion.RECEPTORA)
        else (Criterio.IDENTIDAD, Criterio.REPRESENTACION)
    )
    return Organizacion(
        "org",
        "Organización sintética",
        perfil,
        evidencias=tuple(evidencia(c) for c in criterios) if evidencias is None else evidencias,
        membresias=(Membresia("persona", "Donante", True),) if miembros is None else miembros,
    )


def resolver(org, admin=ADMIN, aprobar=True, motivo="Revisión sintética completa", version=1):
    return org.decidir(
        admin, aprobar, motivo, version, tuple(e.id for e in org.evidencias), AHORA, "decision-1"
    )


def test_rf_iam_04_esc_iam_16_aprobacion_no_muta_original():
    original = organizacion()
    nueva, decision = resolver(original)
    assert original.estado == "Pendiente"
    assert (nueva.estado, nueva.version) == ("Verificada", 2)
    assert (decision.tipo_evento, decision.administrador_id) == ("OrganizacionVerificada", "admin")
    assert (decision.estado_anterior, decision.estado_nuevo) == ("Pendiente", "Verificada")


@pytest.mark.parametrize("faltante", [Criterio.LOGISTICA, Criterio.ESAL, Criterio.OBJETO_SOCIAL])
def test_rf_iam_04_esc_iam_17_31_32_criterio_faltante(faltante):
    org = organizacion(
        evidencias=tuple(
            evidencia(c)
            for c in (Criterio.LOGISTICA, Criterio.ESAL, Criterio.OBJETO_SOCIAL)
            if c is not faltante
        )
    )
    with pytest.raises(DatosInvalidos, match="evidencia_incompleta"):
        resolver(org)
    assert org.estado == "Pendiente"


@pytest.mark.parametrize(
    "admin",
    [
        PERSONA,
        Usuario(
            "inactiva",
            "inactiva@example.org",
            "Inactiva",
            "hash",
            estado="Deshabilitado",
            administrador_global=True,
        ),
    ],
)
def test_rf_iam_04_esc_iam_18_sin_admin_activo(admin):
    with pytest.raises(NoAutorizado):
        resolver(organizacion(), admin=admin)


def test_rf_iam_04_esc_iam_19_conflicto_interes():
    org = organizacion(miembros=(Membresia("admin", "Receptora", True),))
    with pytest.raises(NoAutorizado, match="conflicto_interes"):
        resolver(org)


def test_rf_iam_04_esc_iam_27_28_rechazo_y_reenvio():
    rechazada, decision = resolver(organizacion(), aprobar=False, motivo="Corregir expediente")
    assert decision.tipo_evento == "OrganizacionRechazada"
    reenviada = rechazada.reenviar(2)
    assert (reenviada.estado, reenviada.version) == ("Pendiente", 3)
    assert rechazada.estado == "Rechazada"


def test_rf_iam_04_esc_iam_33_donante_sin_exigir_esal():
    org, decision = resolver(organizacion(PerfilOrganizacion.DONANTE))
    assert org.estado == "Verificada"
    assert set(decision.evidencia_ids) == {"IDENTIDAD", "REPRESENTACION"}


@pytest.mark.parametrize("faltante", [Criterio.IDENTIDAD, Criterio.REPRESENTACION])
def test_rf_iam_04_esc_iam_34_35_donante_incompleto(faltante):
    org = organizacion(
        PerfilOrganizacion.DONANTE,
        evidencias=tuple(
            evidencia(c) for c in (Criterio.IDENTIDAD, Criterio.REPRESENTACION) if c is not faltante
        ),
    )
    with pytest.raises(DatosInvalidos, match="evidencia_incompleta"):
        resolver(org)


def test_representacion_de_otro_usuario_no_cumple():
    org = organizacion(
        PerfilOrganizacion.DONANTE,
        evidencias=(
            evidencia(Criterio.IDENTIDAD),
            evidencia(Criterio.REPRESENTACION, usuario_representado_id="ajeno"),
        ),
    )
    with pytest.raises(DatosInvalidos, match="evidencia_incompleta"):
        resolver(org)


def test_rf_iam_05_esc_iam_20_suspension_y_version_antigua():
    org, _ = resolver(organizacion())
    with pytest.raises(Conflicto):
        org.suspender(ADMIN, "Motivo", 1, AHORA, "decision-2")
    suspendida, decision = org.suspender(ADMIN, "Motivo", 2, AHORA, "decision-2")
    assert (suspendida.estado, suspendida.version) == ("Suspendida", 3)
    assert decision.tipo_evento == "OrganizacionSuspendida"
    with pytest.raises(Conflicto):
        suspendida.reenviar(3)


def test_motivo_vacio_y_evidencia_no_aceptada():
    with pytest.raises(DatosInvalidos, match="motivo_requerido"):
        resolver(organizacion(), motivo=" ")
    org = organizacion(
        evidencias=tuple(
            evidencia(c, resultado="Pendiente")
            for c in (Criterio.ESAL, Criterio.OBJETO_SOCIAL, Criterio.LOGISTICA)
        )
    )
    with pytest.raises(DatosInvalidos, match="evidencia_incompleta"):
        resolver(org)


def test_no_aprueba_por_truthiness_de_texto():
    with pytest.raises(DatosInvalidos, match="decision_invalida"):
        resolver(organizacion(), aprobar="rechazar")
