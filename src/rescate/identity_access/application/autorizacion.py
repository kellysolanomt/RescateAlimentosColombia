"""Evaluación vigente del contrato IAM; sin permisos derivados de datos del cliente."""

from collections.abc import Callable
from datetime import datetime

from rescate.identity_access.application.puertos import (
    RepositorioIdentidad,
    RepositorioOrganizaciones,
)
from rescate.shared.contratos.autorizacion import (
    Accion,
    Actor,
    DecisionAutorizacion,
    Motivo,
    Perfil,
    Resultado,
)
from rescate.shared.contratos.unidad_de_trabajo import FabricaUnidadDeTrabajo
from rescate.shared.errores import NoDisponible


class ServicioAutorizacion:
    def __init__(
        self,
        fabrica: FabricaUnidadDeTrabajo,
        identidades: RepositorioIdentidad,
        organizaciones: RepositorioOrganizaciones,
        reloj: Callable[[], datetime],
    ):
        self.fabrica = fabrica
        self.identidades = identidades
        self.organizaciones = organizaciones
        self.reloj = reloj

    def autorizar(
        self,
        actor: Actor,
        accion: Accion,
        referencia: str | None = None,
        *,
        receptora_id: str | None = None,
    ) -> DecisionAutorizacion:
        # El consumidor sigue siendo responsable de la titularidad del recurso.
        org = None

        def decision(resultado, motivo=None):
            return DecisionAutorizacion(
                resultado,
                accion,
                actor.usuario_id,
                actor.organizacion_id,
                self.reloj(),
                motivo,
                org.estado if org is not None else None,
                org.version if org is not None else None,
            )

        try:
            with self.fabrica() as uow:
                usuario = self.identidades.por_id(uow, actor.usuario_id)
                if usuario is None or usuario.estado != "Activo":
                    return decision(Resultado.DENEGADO, Motivo.USUARIO_INACTIVO)
                if accion is Accion.ADMINISTRAR:
                    if usuario.administrador_global and actor.perfil is Perfil.ADMINISTRADOR:
                        return decision(Resultado.PERMITIDO)
                    return decision(Resultado.DENEGADO, Motivo.PERFIL_INCOMPATIBLE)
                if accion not in (
                    Accion.PUBLICAR,
                    Accion.RESERVAR,
                    Accion.REGISTRAR_RECOGIDA,
                    Accion.CONFIRMAR_RECEPCION,
                ):
                    return decision(Resultado.NO_DISPONIBLE)
                esperado = (
                    Perfil.DONANTE
                    if accion in (Accion.PUBLICAR, Accion.REGISTRAR_RECOGIDA)
                    else Perfil.RECEPTORA
                )
                if actor.perfil is not esperado or not actor.organizacion_id:
                    return decision(Resultado.DENEGADO, Motivo.PERFIL_INCOMPATIBLE)
                org = self.organizaciones.obtener(uow, actor.organizacion_id)
                if org is None:
                    return decision(Resultado.DENEGADO, Motivo.SIN_MEMBRESIA)
                membresias = [m for m in org.membresias if m.usuario_id == usuario.id and m.activa]
                if not membresias:
                    return decision(Resultado.DENEGADO, Motivo.SIN_MEMBRESIA)
                if (
                    actor.perfil is not esperado
                    or org.perfil.value != esperado.value
                    or not any(m.rol == esperado.value for m in membresias)
                ):
                    return decision(Resultado.DENEGADO, Motivo.PERFIL_INCOMPATIBLE)
                estados = (
                    {"Verificada", "Suspendida"}
                    if accion is Accion.CONFIRMAR_RECEPCION
                    else {"Verificada"}
                )
                if org.estado not in estados:
                    return decision(Resultado.DENEGADO, Motivo.ORGANIZACION_NO_VERIFICADA)
                if accion is Accion.REGISTRAR_RECOGIDA:
                    if not receptora_id:
                        return decision(Resultado.NO_DISPONIBLE)
                    receptora = self.organizaciones.obtener(uow, receptora_id)
                    if receptora is None or receptora.perfil.value != Perfil.RECEPTORA.value:
                        return decision(Resultado.DENEGADO, Motivo.PERFIL_INCOMPATIBLE)
                    if receptora.estado != "Verificada":
                        return decision(Resultado.DENEGADO, Motivo.ORGANIZACION_NO_VERIFICADA)
                respuesta = decision(Resultado.PERMITIDO)
            # Incluso un error al cerrar la unidad de trabajo impide conceder permiso.
            return respuesta
        except NoDisponible:
            org = None
            return decision(Resultado.NO_DISPONIBLE)
