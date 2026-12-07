"""Verifica las reglas de dependencia de ADR-001 y las de esquemas de ADR-002.

Analiza src/rescate con ast (imports directos, transitivos y SQL) y los .sql de cada
carpeta de migraciones. Solo usa la biblioteca estándar.

Salida: 0 sin violaciones, 1 con violaciones, 2 si el análisis no pudo completarse.
"""

import argparse
import ast
import re
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path

CAPAS = {"domain", "application", "adapters"}
PERMITIDOS_DOMINIO = ("rescate.shared.errores", "rescate.shared.eventos")
# El puerto UnidadDeTrabajo está en shared.contratos; shared.uow es la implementación SQL.
PERMITIDOS_APLICACION = (
    "rescate.shared.contratos",
    "rescate.shared.errores",
    "rescate.shared.eventos",
)
# Módulos de shared que domain/application pueden importar: deben estar libres de
# frameworks también de forma transitiva (ADR-001, regla 7).
PUERTOS = PERMITIDOS_APLICACION
FAKES = "rescate.shared.fakes"
USA_FAKES = "rescate.shared.dependencias"
UOW = "rescate.shared.uow"
PUERTO_UOW = "rescate.shared.contratos.unidad_de_trabajo"
ESQUEMAS_FIJOS = {
    "shared": "shared/migraciones_sql",
    "iam": "identity_access/adapters/persistence/migraciones",
    "don": "donations_inventory/adapters/persistence/migraciones",
    "res": "reservations_logistics/adapters/persistence/migraciones",
    "cum": "compliance_traceability/adapters/persistence/migraciones",
}
ID = r'"?([A-Za-z_][A-Za-z0-9_$]*)"?'
RE_CALIFICADO = re.compile(r'(?<![\w."])' + ID + r"\s*\.\s*" + ID)
RE_SEARCH_PATH = re.compile(r"\bset\s+(?:local\s+|session\s+)?search_path\b", re.I)
RE_ESQUEMA_NUEVO = re.compile(r"\bcreate\s+schema\s+(?:if\s+not\s+exists\s+)?" + ID, re.I)
RE_DESTINO = re.compile(
    r"\b(?:create\s+(?:unlogged\s+|temp(?:orary)?\s+)?table(?:\s+if\s+not\s+exists)?"
    r"|create\s+(?:or\s+replace\s+)?(?:materialized\s+)?view(?:\s+if\s+not\s+exists)?"
    r"|create\s+sequence(?:\s+if\s+not\s+exists)?"
    r"|alter\s+table(?:\s+if\s+exists)?(?:\s+only)?"
    r"|drop\s+(?:table|view|sequence)(?:\s+if\s+exists)?"
    r"|insert\s+into|update|delete\s+from|truncate(?:\s+table)?|references"
    r"|create\s+(?:unique\s+)?index\s+(?:concurrently\s+)?(?:if\s+not\s+exists\s+)?"
    r"(?:[A-Za-z_]\w*\s+)?on(?:\s+only)?)"
    r"\s+" + ID + r"(\s*\.)?",
    re.I,
)
NO_TABLA = {"set", "cascade", "restrict", "no", "of", "only", "select", "values", "lateral"}
RE_PALABRA_SQL = re.compile(
    r"\b(select|insert|update|delete|from|join|into|create|alter|truncate)\b", re.I
)
RE_REFERENCES_ANTES = re.compile(r"\breferences\s*$", re.I)


@dataclass(frozen=True)
class Hallazgo:
    codigo: str
    archivo: str
    linea: int
    mensaje: str

    @property
    def es_aviso(self) -> bool:
        return self.codigo.startswith("AVISO")


@dataclass(frozen=True)
class Importacion:
    destino: str
    linea: int
    solo_tipos: bool


class AnalisisIncompleto(Exception):
    pass


def bajo(nombre: str, prefijo: str) -> bool:
    return nombre == prefijo or nombre.startswith(prefijo + ".")


def bajo_alguno(nombre: str, prefijos) -> bool:
    return any(bajo(nombre, p) for p in prefijos)


def tipo(destino: str) -> str:
    raiz = destino.split(".")[0]
    if raiz == "rescate":
        return "interno"
    if raiz in sys.stdlib_module_names or raiz == "__future__":
        return "estandar"
    return "tercero"


def es_type_checking(prueba: ast.expr) -> bool:
    return (isinstance(prueba, ast.Name) and prueba.id == "TYPE_CHECKING") or (
        isinstance(prueba, ast.Attribute) and prueba.attr == "TYPE_CHECKING"
    )


class Lector(ast.NodeVisitor):
    """Recoge imports en cualquier nivel, también dentro de funciones."""

    def __init__(self, modulo: str, es_paquete: bool, modulos: set[str]):
        self.modulo = modulo
        self.paquete = modulo if es_paquete else modulo.rpartition(".")[0]
        self.modulos = modulos
        self.solo_tipos = False
        self.importaciones: list[Importacion] = []
        self.dinamicos: list[int] = []

    def _agregar(self, destino: str, linea: int) -> None:
        self.importaciones.append(Importacion(destino, linea, self.solo_tipos))

    def visit_If(self, nodo: ast.If) -> None:
        if es_type_checking(nodo.test):
            anterior, self.solo_tipos = self.solo_tipos, True
            for hijo in nodo.body:
                self.visit(hijo)
            self.solo_tipos = anterior
            for hijo in nodo.orelse:
                self.visit(hijo)
        else:
            self.generic_visit(nodo)

    def visit_Import(self, nodo: ast.Import) -> None:
        for alias in nodo.names:
            self._agregar(alias.name, nodo.lineno)

    def visit_ImportFrom(self, nodo: ast.ImportFrom) -> None:
        if nodo.level:
            partes = self.paquete.split(".")
            if nodo.level - 1 >= len(partes):
                raise AnalisisIncompleto(f"{self.modulo}: import relativo fuera del paquete")
            base = ".".join(partes[: len(partes) - (nodo.level - 1)])
            base = f"{base}.{nodo.module}" if nodo.module else base
        else:
            base = nodo.module or ""
        for alias in nodo.names:
            candidato = f"{base}.{alias.name}"
            self._agregar(candidato if candidato in self.modulos else base, nodo.lineno)

    def visit_Call(self, nodo: ast.Call) -> None:
        funcion = nodo.func
        nombre = funcion.attr if isinstance(funcion, ast.Attribute) else getattr(funcion, "id", "")
        if nombre in {"import_module", "__import__"} and nodo.args:
            argumento = nodo.args[0]
            if isinstance(argumento, ast.Constant) and isinstance(argumento.value, str):
                self._agregar(argumento.value, nodo.lineno)
            else:
                self.dinamicos.append(nodo.lineno)
        self.generic_visit(nodo)


def ubicar(modulo: str, contextos: set[str]) -> tuple[str | None, str | None]:
    """Devuelve (contexto, capa) de un módulo interno."""
    partes = modulo.split(".")
    if len(partes) < 2 or partes[1] not in contextos:
        return None, None
    capa = partes[2] if len(partes) > 2 and partes[2] in CAPAS else "adapters"
    return partes[1], capa


def contexto_de(destino: str, contextos: set[str]) -> str | None:
    partes = destino.split(".")
    return partes[1] if len(partes) > 1 and partes[1] in contextos else None


def permitidos(ctx: str, capa: str) -> tuple[str, ...]:
    """Módulos internos que domain o application pueden importar (reglas 1 y 2)."""
    if capa == "domain":
        return (f"rescate.{ctx}.domain", *PERMITIDOS_DOMINIO)
    return (f"rescate.{ctx}.domain", f"rescate.{ctx}.application", *PERMITIDOS_APLICACION)


def revisar_import(origen: str, imp: Importacion, contextos: set[str]) -> list[tuple[str, str]]:
    """Reglas 1, 2, 4, 5 y 6 sobre un import directo. Devuelve (codigo, mensaje)."""
    ctx, capa = ubicar(origen, contextos)
    clase = tipo(imp.destino)
    ctx_destino = contexto_de(imp.destino, contextos) if clase == "interno" else None
    if ctx and ctx_destino and ctx_destino != ctx:
        return [("R4-CONTEXTO", f"{ctx} importa el interior de {ctx_destino}: {imp.destino}")]
    if bajo(origen, "rescate.shared") and ctx_destino:
        return [("R5-SHARED", f"shared importa el contexto {ctx_destino}: {imp.destino}")]
    if bajo(imp.destino, FAKES) and origen != USA_FAKES and not bajo(origen, FAKES):
        return [("R6-FAKES", f"{FAKES} solo se usa desde pruebas y {USA_FAKES}")]
    if bajo_alguno(origen, PUERTOS) and clase == "tercero" and imp.solo_tipos:
        # ADR-001 r7: excepción aceptada para sqlalchemy.Connection en UnidadDeTrabajo.
        return [("AVISO-TYPE-CHECKING", f"puerto anota con {imp.destino} solo para tipos")]
    if clase == "estandar" or capa not in {"domain", "application"}:
        return []
    codigo = "R1-DOMINIO" if capa == "domain" else "R2-APLICACION"
    if clase == "interno" and bajo_alguno(imp.destino, permitidos(ctx, capa)):
        return []
    if imp.solo_tipos:
        return [("AVISO-TYPE-CHECKING", f"{capa} importa {imp.destino} solo para tipos")]
    pista = f" (el puerto está en {PUERTO_UOW})" if bajo(imp.destino, UOW) else ""
    return [(codigo, f"{capa} no puede importar {imp.destino}{pista}")]


def ancestros(modulo: str, modulos: set[str]) -> list[str]:
    """El módulo y los paquetes que Python ejecuta al importarlo."""
    partes = modulo.split(".")
    return [m for i in range(1, len(partes) + 1) if (m := ".".join(partes[:i])) in modulos]


def cadenas_a_terceros(
    inicio: str,
    grafo: dict[str, list[Importacion]],
    modulos: set[str],
    primer_salto: tuple[str, ...] | None = None,
):
    """Busca en anchura los paquetes de terceros alcanzables en tiempo de ejecución.

    Con primer_salto, desde inicio solo se siguen los imports internos permitidos: los
    demás ya son violaciones directas (R1, R2) y no se vuelven a contar.
    Devuelve {paquete: (cadena de módulos, línea del primer import en inicio)}.
    """
    previo: dict[str, tuple[str | None, int]] = {inicio: (None, 0)}
    cola = deque([inicio])
    encontrados: dict[str, tuple[list[str], int]] = {}

    def cadena(hasta: str) -> tuple[list[str], int]:
        camino, nodo = [], hasta
        while nodo is not None:
            camino.append(nodo)
            nodo = previo[nodo][0]
        camino.reverse()
        return camino, previo[camino[1]][1] if len(camino) > 1 else 0

    while cola:
        actual = cola.popleft()
        for imp in grafo.get(actual, []):
            if imp.solo_tipos:
                continue
            clase = tipo(imp.destino)
            if actual == inicio and primer_salto is not None:
                if clase != "interno" or not bajo_alguno(imp.destino, primer_salto):
                    continue
            if clase == "tercero":
                paquete = imp.destino.split(".")[0]
                if paquete not in encontrados:
                    camino, linea = cadena(actual)
                    encontrados[paquete] = (camino + [paquete], linea or imp.linea)
            elif clase == "interno":
                for siguiente in ancestros(imp.destino, modulos):
                    if siguiente not in previo:
                        previo[siguiente] = (actual, imp.linea)
                        cola.append(siguiente)
    return encontrados


def cargar_modulos(src: Path) -> dict[str, tuple[Path, bool]]:
    modulos = {}
    for archivo in sorted(src.rglob("*.py")):
        if "__pycache__" in archivo.parts:
            continue
        partes = archivo.relative_to(src.parent).with_suffix("").parts
        es_paquete = partes[-1] == "__init__"
        nombre = ".".join(partes[:-1] if es_paquete else partes)
        modulos[nombre] = (archivo, es_paquete)
    return modulos


def leer_ast(archivo: Path) -> ast.Module:
    try:
        return ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
    except (SyntaxError, UnicodeDecodeError) as error:
        raise AnalisisIncompleto(f"{archivo}: {error}") from error


def es_docstring(nodo: ast.AST, padres: dict[ast.AST, ast.AST]) -> bool:
    expr = padres.get(nodo)
    if not isinstance(expr, ast.Expr):
        return False
    cuerpo = getattr(padres.get(expr), "body", None)
    return bool(cuerpo) and cuerpo[0] is expr


def limpiar_sql(texto: str) -> str:
    """Reemplaza comentarios y literales '…' por espacios, conservando las líneas."""
    salida, i, n = [], 0, len(texto)
    while i < n:
        if texto.startswith("--", i):
            fin = texto.find("\n", i)
            fin = n if fin == -1 else fin
        elif texto.startswith("/*", i):
            fin = texto.find("*/", i + 2)
            fin = n if fin == -1 else fin + 2
        elif texto[i] == "'":
            fin = i + 1
            while fin < n:
                if texto[fin] == "'" and texto.startswith("''", fin):
                    fin += 2
                elif texto[fin] == "'":
                    fin += 1
                    break
                else:
                    fin += 1
        else:
            salida.append(texto[i])
            i += 1
            continue
        salida.append(re.sub(r"[^\n]", " ", texto[i:fin]))
        i = fin
    return "".join(salida)


def linea_de(texto: str, posicion: int) -> int:
    return texto.count("\n", 0, posicion) + 1


def revisar_sql(texto: str, propio: str, esquemas: set[str]):
    """Reglas de ADR-002 sobre una migración. Devuelve (codigo, linea, mensaje)."""
    sql = limpiar_sql(texto)
    hallazgos = []
    for m in RE_SEARCH_PATH.finditer(sql):
        hallazgos.append(
            ("SQL-SEARCH-PATH", linea_de(sql, m.start()), "no se depende de search_path")
        )
    for m in RE_ESQUEMA_NUEVO.finditer(sql):
        if m.group(1).lower() != propio:
            hallazgos.append(
                ("SQL-ESQUEMA-AJENO", linea_de(sql, m.start()), f"crea el esquema {m.group(1)}")
            )
    for m in RE_CALIFICADO.finditer(sql):
        esquema = m.group(1).lower()
        if esquema in esquemas and esquema != propio:
            fk = RE_REFERENCES_ANTES.search(sql, 0, m.start())
            codigo = "SQL-FK-AJENA" if fk else "SQL-ESQUEMA-AJENO"
            objeto = f"{m.group(1)}.{m.group(2)}"
            hallazgos.append(
                (codigo, linea_de(sql, m.start()), f"{objeto} no es del esquema {propio}")
            )
    for m in RE_DESTINO.finditer(sql):
        nombre, calificado = m.group(1), m.group(2)
        if calificado or nombre.lower() in NO_TABLA:
            continue
        hallazgos.append(
            ("SQL-SIN-ESQUEMA", linea_de(sql, m.start(1)), f"{nombre} sin esquema (usa {propio}.)")
        )
    return hallazgos


def revisar_sql_dinamico(arbol: ast.Module, ctx: str, ajenos: set[str]):
    """schema= en llamadas (p. ej. Table de SQLAlchemy) y SQL armado con f-string.

    Las partes literales de un f-string las revisa el análisis de cadenas; aquí solo se
    avisa que el resto se calcula en ejecución. Devuelve (codigo, linea, mensaje).
    """
    hallazgos = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call):
            for argumento in nodo.keywords:
                if argumento.arg != "schema":
                    continue
                valor = argumento.value
                if isinstance(valor, ast.Constant):
                    if isinstance(valor.value, str) and valor.value.lower() in ajenos:
                        hallazgos.append(
                            ("SQL-PY-AJENO", valor.lineno, f"{ctx} usa schema={valor.value!r}")
                        )
                else:
                    hallazgos.append(
                        ("AVISO-SQL-DINAMICO", valor.lineno, "esquema calculado en schema=")
                    )
        elif isinstance(nodo, ast.JoinedStr):
            literal = "".join(
                parte.value
                for parte in nodo.values
                if isinstance(parte, ast.Constant) and isinstance(parte.value, str)
            )
            interpola = any(isinstance(parte, ast.FormattedValue) for parte in nodo.values)
            if interpola and RE_PALABRA_SQL.search(literal):
                hallazgos.append(
                    ("AVISO-SQL-DINAMICO", nodo.lineno, "SQL armado con f-string; revisar a mano")
                )
    return hallazgos


def mapa_migraciones(src: Path) -> dict[str, Path]:
    """Lee ESQUEMAS de shared/migraciones.py; si no puede, usa el mapeo de ADR-002."""
    archivo = src / "shared" / "migraciones.py"
    if archivo.exists():
        for nodo in ast.walk(leer_ast(archivo)):
            objetivo = (
                getattr(nodo, "target", None) or (getattr(nodo, "targets", None) or [None])[0]
            )
            if getattr(objetivo, "id", None) == "ESQUEMAS" and isinstance(nodo.value, ast.Dict):
                mapa = {}
                for clave, valor in zip(nodo.value.keys, nodo.value.values, strict=True):
                    # ast.walk recorre en anchura: se ordena por posición en el código.
                    constantes = [
                        c
                        for c in ast.walk(valor)
                        if isinstance(c, ast.Constant) and isinstance(c.value, str)
                    ]
                    constantes.sort(key=lambda c: (c.lineno, c.col_offset))
                    partes = [c.value for c in constantes]
                    if isinstance(clave, ast.Constant) and partes:
                        mapa[clave.value] = src.joinpath(*partes)
                if mapa:
                    return mapa
    return {esquema: src / ruta for esquema, ruta in ESQUEMAS_FIJOS.items()}


def analizar(raiz: Path) -> list[Hallazgo]:
    src = raiz / "src" / "rescate"
    if not src.is_dir():
        raise AnalisisIncompleto(f"no existe {src}")
    contextos = {d.name for d in src.iterdir() if d.is_dir() and (d / "__init__.py").exists()}
    contextos -= {"shared"}
    modulos = cargar_modulos(src)
    nombres = set(modulos)
    esquemas = set(mapa_migraciones(src))
    esquema_de = {
        ctx: esquema
        for esquema, ruta in mapa_migraciones(src).items()
        for ctx in contextos
        if src / ctx in ruta.parents
    }
    grafo: dict[str, list[Importacion]] = {}
    hallazgos: list[Hallazgo] = []

    def relativo(archivo: Path) -> str:
        return archivo.relative_to(raiz).as_posix()

    for nombre, (archivo, es_paquete) in modulos.items():
        arbol = leer_ast(archivo)
        lector = Lector(nombre, es_paquete, nombres)
        lector.visit(arbol)
        grafo[nombre] = lector.importaciones
        for imp in lector.importaciones:
            for codigo, mensaje in revisar_import(nombre, imp, contextos):
                hallazgos.append(Hallazgo(codigo, relativo(archivo), imp.linea, mensaje))
        for linea in lector.dinamicos:
            hallazgos.append(
                Hallazgo(
                    "AVISO-IMPORT-DINAMICO",
                    relativo(archivo),
                    linea,
                    "import con nombre calculado; revisar a mano",
                )
            )
        ctx = contexto_de(nombre, contextos)
        if ctx:
            padres = {
                hijo: padre for padre in ast.walk(arbol) for hijo in ast.iter_child_nodes(padre)
            }
            ajenos = esquemas - {esquema_de.get(ctx)}
            hallazgos.extend(
                Hallazgo(codigo, relativo(archivo), linea, mensaje)
                for codigo, linea, mensaje in revisar_sql_dinamico(arbol, ctx, ajenos)
            )
            for nodo in ast.walk(arbol):
                if not (isinstance(nodo, ast.Constant) and isinstance(nodo.value, str)):
                    continue
                if es_docstring(nodo, padres) or not RE_PALABRA_SQL.search(nodo.value):
                    continue
                sql = limpiar_sql(nodo.value)
                for m in RE_CALIFICADO.finditer(sql):
                    if m.group(1).lower() in ajenos:
                        hallazgos.append(
                            Hallazgo(
                                "SQL-PY-AJENO",
                                relativo(archivo),
                                nodo.lineno + sql.count("\n", 0, m.start()),
                                f"SQL de {ctx} usa {m.group(1)}.{m.group(2)}",
                            )
                        )

    for nombre, (archivo, _) in modulos.items():
        ctx, capa = ubicar(nombre, contextos)
        if capa in {"domain", "application"}:
            filtro = permitidos(ctx, capa)
        elif bajo_alguno(nombre, PUERTOS):
            filtro = None  # un puerto tampoco puede importar frameworks directamente
        else:
            continue
        cadenas = cadenas_a_terceros(nombre, grafo, nombres, filtro)
        for paquete, (cadena, linea) in sorted(cadenas.items()):
            hallazgos.append(
                Hallazgo(
                    "R7-TRANSITIVO",
                    relativo(archivo),
                    linea,
                    f"llega a {paquete}: {' -> '.join(cadena)}",
                )
            )

    for esquema, carpeta in mapa_migraciones(src).items():
        for archivo in sorted(carpeta.glob("*.sql")) if carpeta.is_dir() else []:
            texto = archivo.read_text(encoding="utf-8")
            for codigo, linea, mensaje in revisar_sql(texto, esquema, esquemas | {"public"}):
                hallazgos.append(Hallazgo(codigo, relativo(archivo), linea, mensaje))

    return sorted(set(hallazgos), key=lambda h: (h.archivo, h.linea, h.codigo, h.mensaje))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--raiz",
        type=Path,
        default=Path(__file__).resolve().parents[3],
        help="raíz del repositorio o de una copia extraída (contiene src/rescate)",
    )
    args = parser.parse_args()
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8")
    try:
        hallazgos = analizar(args.raiz.resolve())
    except (AnalisisIncompleto, OSError) as error:
        print(f"Análisis incompleto: {error}", file=sys.stderr)
        return 2
    for h in hallazgos:
        print(f"{h.codigo}  {h.archivo}:{h.linea}  {h.mensaje}")
    violaciones = sum(not h.es_aviso for h in hallazgos)
    print(f"Violaciones: {violaciones} · Avisos: {len(hallazgos) - violaciones}")
    return int(violaciones > 0)


if __name__ == "__main__":
    raise SystemExit(main())
