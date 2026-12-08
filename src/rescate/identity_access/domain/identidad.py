"""Identidad y sesión; sin dependencias de infraestructura."""

import re
from dataclasses import dataclass, field
from datetime import datetime

from rescate.shared.errores import DatosInvalidos


def normalizar_correo(correo: str) -> str:
    normalizado = correo.strip().lower()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", normalizado):
        raise DatosInvalidos("correo_invalido", "Correo inválido")
    return normalizado


@dataclass(frozen=True)
class Usuario:
    id: str
    correo: str
    nombre: str
    hash_credencial: str = field(repr=False)
    estado: str = "Activo"
    administrador_global: bool = False


@dataclass(frozen=True)
class Sesion:
    id: str
    usuario_id: str
    creada_en: datetime
    expira_en: datetime
    revocada_en: datetime | None = None

    def vigente(self, ahora: datetime) -> bool:
        return self.revocada_en is None and self.creada_en <= ahora < self.expira_en
