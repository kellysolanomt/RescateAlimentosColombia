from rescate.shared.errores import Conflicto


class RepositorioOrganizacionesMemoria:
    def __init__(self):
        self.organizaciones = {}
        self.decisiones = {}
        self.movimientos = []
        self.altas = []

    def registrar_alta(self, uow, datos):
        self.altas.append(datos)
        uow.al_revertir(lambda: self.altas.remove(datos))

    def crear(self, uow, org):
        if any(
            o.datos.identificacion_tipo == org.datos.identificacion_tipo
            and o.datos.identificacion_valor == org.datos.identificacion_valor
            for o in self.organizaciones.values()
        ):
            raise Conflicto("identificacion_duplicada")
        self.organizaciones[org.id] = org
        uow.al_revertir(lambda: self.organizaciones.pop(org.id, None))

    def obtener(self, uow, id):
        return self.organizaciones.get(id)

    def guardar(self, uow, org, version):
        anterior = self.organizaciones[org.id]
        if anterior.version != version:
            raise Conflicto("version_organizacion_desactualizada")
        self.organizaciones[org.id] = org
        uow.al_revertir(lambda: self.organizaciones.__setitem__(org.id, anterior))

    def guardar_decision(self, uow, decision):
        self.decisiones[decision.id] = decision
        uow.al_revertir(lambda: self.decisiones.pop(decision.id, None))

    def movimiento(self, uow, datos):
        self.movimientos.append(datos)
        uow.al_revertir(lambda: self.movimientos.remove(datos))
