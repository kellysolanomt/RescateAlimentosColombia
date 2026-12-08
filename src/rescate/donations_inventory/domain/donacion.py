"""Donación y punto de recogida (domain.md §3.2; data-model.md «Donacion»)."""

from dataclasses import dataclass
from datetime import datetime

from rescate.shared.errores import DatosInvalidos

MUNICIPIOS = ("Funza", "Mosquera", "Madrid")


@dataclass(frozen=True)
class PuntoRecogida:
    direccion: str
    municipio: str

    def __post_init__(self) -> None:
        if not self.direccion.strip():
            raise DatosInvalidos("direccion_requerida")
        if self.municipio not in MUNICIPIOS:
            raise DatosInvalidos("municipio_no_admitido", municipio=self.municipio)


@dataclass(frozen=True)
class Donacion:
    id: str
    donante_id: str
    punto_recogida: PuntoRecogida
    lotes: tuple[str, ...]
    creada_en: datetime
    publicada_en: datetime | None = None  # nulo si todos los lotes quedaron en Borrador

    def __post_init__(self) -> None:
        if not self.lotes:
            raise DatosInvalidos("donacion_sin_lotes")  # I-DON-1


@dataclass(frozen=True)
class SolicitudPublicacion:
    """Idempotencia de la publicación por organización y clave (research R3)."""

    organizacion_id: str
    clave: str
    huella: str
    donacion_id: str
    creada_en: datetime
