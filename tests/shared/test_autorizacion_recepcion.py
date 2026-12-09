import pytest

from rescate.shared.contratos.autorizacion import Accion, Actor, Perfil, Resultado
from rescate.shared.fakes import AutorizacionFake, OrganizacionFake


@pytest.mark.parametrize("estado", ["VERIFICADA", "SUSPENDIDA"])
def test_contrato_recepcion_activa_admite_cierre(estado):
    autorizacion = AutorizacionFake({"receptora": OrganizacionFake(Perfil.RECEPTORA, estado)})
    actor = Actor("persona", "receptora", Perfil.RECEPTORA)
    assert (
        autorizacion.autorizar(actor, Accion.CONFIRMAR_RECEPCION).resultado is Resultado.PERMITIDO
    )
    if estado == "SUSPENDIDA":
        assert autorizacion.autorizar(actor, Accion.RESERVAR).resultado is Resultado.DENEGADO


def test_contrato_recogida_requiere_receptora_verificada():
    organizaciones = {
        "donante": OrganizacionFake(Perfil.DONANTE),
        "receptora": OrganizacionFake(Perfil.RECEPTORA),
    }
    autorizacion = AutorizacionFake(organizaciones)
    actor = Actor("persona", "donante", Perfil.DONANTE)
    assert (
        autorizacion.autorizar(actor, Accion.REGISTRAR_RECOGIDA).resultado
        is Resultado.NO_DISPONIBLE
    )
    assert (
        autorizacion.autorizar(
            actor, Accion.REGISTRAR_RECOGIDA, "reserva", receptora_id="receptora"
        ).resultado
        is Resultado.PERMITIDO
    )
    organizaciones["receptora"].estado = "SUSPENDIDA"
    assert (
        autorizacion.autorizar(
            actor, Accion.REGISTRAR_RECOGIDA, "reserva", receptora_id="receptora"
        ).resultado
        is Resultado.DENEGADO
    )
