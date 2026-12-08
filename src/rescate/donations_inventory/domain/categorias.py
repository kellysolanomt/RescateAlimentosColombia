"""Categorías admitidas del piloto (domain.md §3.3). Constante del dominio: en E2 nadie las
edita, así que no tienen tabla (research R3)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Categoria:
    codigo: str
    nombre: str
    requiere_cadena_frio: bool = False


CATEGORIAS: tuple[Categoria, ...] = (
    Categoria("CAT-01", "Panadería seca (sin rellenos refrigerados)"),
    Categoria("CAT-02", "Granos, cereales, harinas y pastas secas"),
    Categoria("CAT-03", "Enlatados y conservas cerradas"),
    Categoria("CAT-04", "Frutas y hortalizas frescas a temperatura ambiente"),
    Categoria("CAT-05", "Snacks y confitería empacados"),
    Categoria("CAT-06", "Bebidas y lácteos UHT cerrados"),
)

CODIGOS = frozenset(categoria.codigo for categoria in CATEGORIAS)


class CatalogoCategorias:
    """Puerto `CatalogoCategorias` que consume CUM (RF-DON-11; contracts/puertos.md). Su tipo
    pasa a `shared/contratos/categorias.py` con el PR-2 (research R7)."""

    def listar(self) -> list[Categoria]:
        return list(CATEGORIAS)  # copia: quien la recibe no altera la constante
