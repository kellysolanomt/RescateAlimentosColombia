"""Historia 4: CUM consulta las categorías admitidas (RF-DON-11; contracts/puertos.md)."""

from rescate.main import create_app
from rescate.shared.dependencias import construir


def test_esc_don_52_cum_consulta_las_categorias_admitidas(cfg):
    """ESC-DON-52 @RF-DON-11 — por `deps.extras["catalogo_categorias"]`, sin unidad de trabajo
    ni base (sustituto del PR-2 a shared/, research R7)."""
    deps = construir(cfg)
    create_app(cfg, deps)

    categorias = deps.extras["catalogo_categorias"].listar()

    assert [(c.codigo, c.nombre, c.requiere_cadena_frio) for c in categorias] == [
        ("CAT-01", "Panadería seca (sin rellenos refrigerados)", False),
        ("CAT-02", "Granos, cereales, harinas y pastas secas", False),
        ("CAT-03", "Enlatados y conservas cerradas", False),
        ("CAT-04", "Frutas y hortalizas frescas a temperatura ambiente", False),
        ("CAT-05", "Snacks y confitería empacados", False),
        ("CAT-06", "Bebidas y lácteos UHT cerrados", False),
    ]


def test_el_catalogo_de_categorias_no_se_puede_alterar_desde_fuera(cfg):
    deps = construir(cfg)
    create_app(cfg, deps)

    primera = deps.extras["catalogo_categorias"].listar()
    primera.clear()

    assert len(deps.extras["catalogo_categorias"].listar()) == 6
