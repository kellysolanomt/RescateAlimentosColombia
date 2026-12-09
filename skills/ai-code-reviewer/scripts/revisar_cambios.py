"""Primera pasada determinista de ai-code-reviewer sobre los cambios de una rama.

Revisa solo las líneas agregadas o modificadas desde la base (por defecto origin/develop),
incluidos los cambios sin confirmar. En Python usa ast; en Markdown, las rutas y nombres
de prueba citados entre comillas invertidas o en enlaces. Solo usa la biblioteca estándar.

Salida: 0 sin hallazgos que bloqueen, 1 con hallazgos, 2 si no se pudo analizar.
Los avisos (AVISO-…) no cambian la salida: se revisan a mano.
"""

import argparse
import ast
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

LOG = {"debug", "info", "warning", "error", "exception", "critical", "log"}
HTTP = {"requests", "httpx"}
# Solo las llamadas que hacen la petición; `httpx.Timeout(…)` o `requests.Session()` no la hacen.
VERBOS_HTTP = {"get", "post", "put", "patch", "delete", "head", "options", "request", "stream"}
AMPLIOS = {"Exception", "BaseException"}
SENSIBLE = re.compile(
    r"(password|contrasena|contraseña|token|api_?key|secret|codigo_recogida|imagen|contenido)",
    re.IGNORECASE,
)
MODELO_IA = re.compile(r"\b(gemini-[\w.-]+|gpt-[\w.-]+|claude-[\w.-]+)\b")
# El emoji va escapado para que el script no se marque a sí mismo.
MARCA_IA = re.compile(
    r"(Co-Authored-By:\s*Claude|Generated with \[?Claude|" + "\N{ROBOT FACE}" + r" Generated)",
    re.IGNORECASE,
)
RUTA = re.compile(r"`((?:src|tests|docs|skills|specs|scripts)/[^`\s*<>]+?)`")
ENLACE = re.compile(r"\]\(((?!https?:|#|mailto:)[^)\s#]+)(?:#[^)]*)?\)")
PRUEBA = re.compile(r"`(test_[a-z0-9_]+)`")
ESCENARIO = re.compile(r"ESC-[A-Z]+-\d+")
CON_EXTENSION = re.compile(r"\.(py|md|mmd|sql|json|toml|ya?ml|csv|feature|patch)$")


@dataclass(frozen=True)
class Hallazgo:
    codigo: str
    archivo: str
    linea: int
    mensaje: str

    def __str__(self) -> str:
        return f"{self.codigo}  {self.archivo}:{self.linea}  {self.mensaje}"


EXCLUIDOS = ("skills/ai-code-reviewer/evidence/", "docs/ai-sessions/")


def git(raiz: Path, *args: str) -> str:
    # core.quotePath=false: rutas con tildes sin comillas ni escapes octales.
    # errors="replace": un archivo que no está en UTF-8 no rompe la lectura del diff.
    salida = subprocess.run(
        ["git", "-C", str(raiz), "-c", "core.quotePath=false", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if salida.returncode != 0:
        raise RuntimeError(salida.stderr.strip() or f"git {' '.join(args)} falló")
    return salida.stdout


def lineas_cambiadas(raiz: Path, base: str) -> dict[str, set[int]]:
    """Archivo -> números de línea agregados o modificados, contra el ancestro común."""
    ancestro = git(raiz, "merge-base", base, "HEAD").strip()
    # Prefijos y formato fijos: la configuración de git de cada quien no altera el diff.
    diff = git(
        raiz,
        "diff",
        "--unified=0",
        "--no-color",
        "--no-renames",
        "--no-ext-diff",
        "--no-textconv",
        "--src-prefix=a/",
        "--dst-prefix=b/",
        ancestro,
    )
    cambios: dict[str, set[int]] = {}
    actual = None
    anterior = ""
    for linea in diff.splitlines():
        # Una línea agregada que empieza por "++ " también se ve como "+++ ": la cabecera
        # del archivo siempre va justo después de la línea "--- ".
        if linea.startswith("+++ ") and anterior.startswith("--- "):
            # git agrega un tabulador al final si la ruta tiene espacios.
            ruta = linea[4:].rstrip("\t")
            actual = None if ruta == "/dev/null" else ruta.removeprefix("b/")
            if actual:
                cambios.setdefault(actual, set())
        elif linea.startswith("@@") and actual:
            m = re.search(r"\+(\d+)(?:,(\d+))?", linea)
            inicio, cuenta = int(m.group(1)), int(m.group(2) or 1)
            cambios[actual].update(range(inicio, inicio + cuenta))
        anterior = linea
    # Archivos nuevos sin confirmar: git diff no los muestra.
    for nuevo in git(raiz, "ls-files", "--others", "--exclude-standard").splitlines():
        ruta = raiz / nuevo
        if ruta.is_file():
            cambios[nuevo] = set(range(1, len(leer(ruta).splitlines()) + 1))
    return {a: n for a, n in cambios.items() if n}


def leer(ruta: Path) -> str:
    # utf-8-sig: un BOM de un editor de Windows no se vuelve un error de sintaxis falso.
    return ruta.read_text(encoding="utf-8-sig", errors="replace")


def nombre(nodo: ast.AST) -> str:
    if isinstance(nodo, ast.Name):
        return nodo.id
    if isinstance(nodo, ast.Attribute):
        return f"{nombre(nodo.value)}.{nodo.attr}"
    if isinstance(nodo, ast.Tuple):
        return f"({', '.join(nombre(e) for e in nodo.elts)})"
    return ""


def es_log(llamada: ast.Call) -> bool:
    return isinstance(llamada.func, ast.Attribute) and llamada.func.attr in LOG


def toca(nodo: ast.AST, lineas: set[int]) -> bool:
    fin = getattr(nodo, "end_lineno", nodo.lineno)
    return any(n in lineas for n in range(nodo.lineno, fin + 1))


def revisar_python(archivo: str, texto: str, lineas: set[int]) -> list[Hallazgo]:
    try:
        arbol = ast.parse(texto)
    except SyntaxError as error:
        return [Hallazgo("ERROR-SINTAXIS", archivo, error.lineno or 0, str(error.msg))]
    hallazgos: list[Hallazgo] = []
    en_src = archivo.startswith("src/")
    en_nucleo = en_src and ("/domain/" in archivo or "/application/" in archivo)
    es_prueba = archivo.startswith("tests/") and Path(archivo).name.startswith("test_")
    # Un comando de consola (`if __name__ == "__main__"`) escribe en stdout/stderr a propósito.
    es_comando = "__main__" in texto

    def h(codigo: str, nodo: ast.AST, mensaje: str) -> None:
        hallazgos.append(Hallazgo(codigo, archivo, nodo.lineno, mensaje))

    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.ExceptHandler) and toca(nodo, lineas):
            tipo = nombre(nodo.type) if nodo.type is not None else ""
            tipos = (
                [nombre(e) for e in nodo.type.elts] if isinstance(nodo.type, ast.Tuple) else [tipo]
            )
            amplio = nodo.type is None or any(t in AMPLIOS for t in tipos)
            relanza = any(isinstance(n, ast.Raise) for n in ast.walk(nodo))
            registra = any(isinstance(n, ast.Call) and es_log(n) for n in ast.walk(nodo))
            usa_error = nodo.name is not None and any(
                isinstance(n, ast.Name) and n.id == nodo.name for n in ast.walk(nodo)
            )
            if amplio and not (relanza or registra or usa_error):
                h("ERROR-TRAGADO", nodo, f"except {tipo or '(sin tipo)'} sin relanzar ni registrar")
            elif not (relanza or registra or usa_error) and all(
                isinstance(s, ast.Pass) for s in nodo.body
            ):
                h(
                    "AVISO-EXCEPT-PASS",
                    nodo,
                    f"except {tipo}: pass; confirma que ignorarlo es una regla",
                )
        if not isinstance(nodo, ast.Call) or not toca(nodo, lineas):
            continue
        funcion = nombre(nodo.func)
        claves = {k.arg for k in nodo.keywords}
        if en_src and funcion == "print" and not es_comando:
            h("PRINT", nodo, "print en código de la aplicación; usa logging.getLogger(__name__)")
        if en_nucleo and funcion == "float":
            h(
                "FLOAT-CANTIDAD",
                nodo,
                "float en domain/application; cantidades y dinero van en Decimal",
            )
        if (
            en_src
            and funcion.endswith(("datetime.now", "datetime.utcnow"))
            and not nodo.args
            and "tz" not in claves
        ):
            h("FECHA-SIN-ZONA", nodo, f"{funcion}() sin zona horaria; usa UTC o el reloj inyectado")
        partes = funcion.split(".")
        if en_src and partes[0] in HTTP and partes[-1] in VERBOS_HTTP and "timeout" not in claves:
            h(
                "SIN-TIEMPO-LIMITE",
                nodo,
                f"{funcion} sin timeout=; una dependencia colgada bloquea la petición",
            )
        if en_src and es_log(nodo):
            for k in nodo.keywords:
                if k.arg == "extra" and isinstance(k.value, ast.Dict):
                    for clave in k.value.keys:
                        if isinstance(clave, ast.Constant) and SENSIBLE.search(str(clave.value)):
                            h(
                                "AVISO-LOG-SENSIBLE",
                                nodo,
                                f"log con '{clave.value}': ¿secreto o dato personal?",
                            )
    if es_prueba:
        # Funciones de módulo y métodos de clases Test…, también async.
        candidatas = [
            n
            for padre in [arbol, *(c for c in arbol.body if isinstance(c, ast.ClassDef))]
            for n in padre.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        for nodo in candidatas:
            if nodo.name.startswith("test_") and toca(nodo, lineas):
                # pytest-bdd: el escenario se declara vacío y afirma en sus pasos.
                es_bdd = any(
                    "scenario" in nombre(getattr(d, "func", d)) for d in nodo.decorator_list
                )
                afirma = es_bdd or any(
                    isinstance(n, ast.Assert)
                    or (
                        isinstance(n, (ast.With, ast.AsyncWith))
                        and any("raises" in ast.unparse(i.context_expr) for i in n.items)
                    )
                    or (
                        isinstance(n, ast.Call)
                        and nombre(n.func).split(".")[-1].startswith("assert")
                    )
                    for n in ast.walk(nodo)
                )
                llama = any(isinstance(n, ast.Call) for n in ast.walk(nodo))
                if not afirma and llama:
                    h(
                        "AVISO-PRUEBA-SIN-AFIRMACION",
                        nodo,
                        f"{nodo.name} solo comprueba que no se lance una excepción; ¿basta?",
                    )
                elif not afirma:
                    h(
                        "PRUEBA-SIN-AFIRMACION",
                        nodo,
                        f"{nodo.name} no tiene assert ni pytest.raises",
                    )
                doc = ast.get_docstring(nodo) or ""
                if (
                    (ESCENARIO.search(doc) or "_esc_" in nodo.name)
                    and not es_bdd
                    and "_rf_" not in nodo.name
                    and "@RF-" not in doc
                    and "@NFR-" not in doc
                ):
                    h(
                        "AVISO-PRUEBA-SIN-RF",
                        nodo,
                        f"{nodo.name} cubre un escenario sin @RF-… (principio I)",
                    )
    return hallazgos


def revisar_texto(
    archivo: str, texto: str, lineas: set[int], raiz: Path, pruebas: set[str]
) -> list[Hallazgo]:
    hallazgos: list[Hallazgo] = []
    es_md = archivo.endswith(".md")
    for numero, linea in enumerate(texto.splitlines(), start=1):
        if numero not in lineas:
            continue
        if MARCA_IA.search(linea):
            hallazgos.append(
                Hallazgo(
                    "MARCA-IA",
                    archivo,
                    numero,
                    "marca de autoría de IA (constitución, principio VII)",
                )
            )
        for modelo in [] if archivo.startswith("tests/") else MODELO_IA.findall(linea):
            hallazgos.append(
                Hallazgo(
                    "AVISO-MODELO-IA",
                    archivo,
                    numero,
                    f"'{modelo}': verifica en la documentación oficial que siga vigente",
                )
            )
        if not es_md:
            continue
        for ruta in RUTA.findall(linea):
            ruta = ruta.rstrip(".,;:")
            if CON_EXTENSION.search(ruta) and not (raiz / ruta).exists():
                hallazgos.append(
                    Hallazgo("REF-INEXISTENTE", archivo, numero, f"`{ruta}` no existe en esta rama")
                )
        for destino in ENLACE.findall(linea):
            if not (raiz / archivo).parent.joinpath(destino).resolve().exists():
                hallazgos.append(
                    Hallazgo(
                        "ENLACE-ROTO", archivo, numero, f"({destino}) no resuelve desde {archivo}"
                    )
                )
        for prueba in PRUEBA.findall(linea):
            if prueba not in pruebas:
                hallazgos.append(
                    Hallazgo(
                        "AVISO-PRUEBA-INEXISTENTE",
                        archivo,
                        numero,
                        f"`{prueba}` no está definida en tests/",
                    )
                )
    return hallazgos


def nombres_de_pruebas(raiz: Path) -> set[str]:
    nombres = set()
    for ruta in (raiz / "tests").rglob("test_*.py"):
        nombres.add(ruta.stem)  # también se cita el módulo
        nombres.update(re.findall(r"^\s*(?:async\s+)?def (test_\w+)", leer(ruta), re.MULTILINE))
    return nombres


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raiz", default=".", help="raíz del repositorio (por defecto, la actual)")
    parser.add_argument("--base", default="origin/develop", help="rama o commit base")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    raiz = Path(args.raiz).resolve()
    try:
        cambios = lineas_cambiadas(raiz, args.base)
    except (RuntimeError, OSError) as error:
        print(f"No se pudo calcular el diff: {error}", file=sys.stderr)
        return 2
    pruebas = nombres_de_pruebas(raiz)
    hallazgos: list[Hallazgo] = []
    revisados = 0
    for archivo, lineas in sorted(cambios.items()):
        ruta = raiz / archivo
        # evidence/ contiene los defectos sembrados a propósito, como texto de ejemplo, y
        # docs/ai-sessions/ transcripciones que citan rutas y modelos tal como se dijeron.
        if not ruta.is_file() or archivo.startswith(EXCLUIDOS):
            continue
        revisados += 1
        texto = leer(ruta)
        if archivo.endswith(".py"):
            hallazgos += revisar_python(archivo, texto, lineas)
        hallazgos += revisar_texto(archivo, texto, lineas, raiz, pruebas)
    for hallazgo in hallazgos:
        print(hallazgo)
    bloquean = [x for x in hallazgos if not x.codigo.startswith("AVISO-")]
    avisos = len(hallazgos) - len(bloquean)
    print(f"Archivos revisados: {revisados} · Hallazgos: {len(bloquean)} · Avisos: {avisos}")
    return 1 if bloquean else 0


if __name__ == "__main__":
    sys.exit(main())
