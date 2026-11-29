"""Auditoría determinista de la RTM de RescateAlimentos Colombia.

Uso (desde la raíz del repositorio):
    python .opencode/skills/rtm-auditor/scripts/audit_rtm.py [--specs docs/specs] [--write]

Lee, por cada contexto de docs/specs/<contexto>/: requirements.md, *.feature y
traceability.csv. Lee las reglas RN-NN de docs/plan/propuesta.md §7.
Imprime un reporte en Markdown. Código de salida 1 si hay errores.
Con --write regenera docs/specs/rtm.csv como unión ordenada de los
traceability.csv de los contextos (solo si no hay errores).

Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

COLUMNAS = [
    "id", "tipo", "descripcion", "bounded_context", "reglas_negocio",
    "escenarios_bdd", "archivo_feature", "responsable", "estado",
]
RE_REQ = re.compile(r"\b(?:RF|NFR)-[A-Z]{3}-\d{2}\b")
RE_REQ_HEADING = re.compile(r"^#{2,4}\s+((?:RF|NFR)-[A-Z]{3}-\d{2})\b")
RE_RN = re.compile(r"\bRN-\d{2}\b")
RE_ESC = re.compile(r"\bESC-[A-Z]{3}-\d{2}\b")
RE_ESCENARIO = re.compile(r"^\s*(Escenario|Esquema del escenario|Ejemplo)\s*:\s*(.+)$")


@dataclass
class Escenario:
    titulo: str
    archivo: str
    linea: int
    tags: list[str] = field(default_factory=list)

    @property
    def reqs(self) -> set[str]:
        return {t for t in self.tags if RE_REQ.fullmatch(t)}

    @property
    def reglas(self) -> set[str]:
        return {t for t in self.tags if RE_RN.fullmatch(t)}

    @property
    def escs(self) -> list[str]:
        return [t for t in self.tags if RE_ESC.fullmatch(t)]


@dataclass
class Hallazgo:
    nivel: str  # ERROR | AVISO
    codigo: str
    detalle: str


def leer_requisitos(path: Path) -> dict[str, set[str]]:
    """Devuelve {id_requisito: reglas declaradas en su sección}."""
    reqs: dict[str, set[str]] = {}
    actual = None
    for linea in path.read_text(encoding="utf-8").splitlines():
        m = RE_REQ_HEADING.match(linea)
        if m:
            actual = m.group(1)
            reqs.setdefault(actual, set())
            continue
        if linea.startswith("## "):
            actual = None
        if actual and "**Reglas:**" in linea:
            texto = linea.split("**Reglas:**", 1)[1].split("**Prioridad", 1)[0]
            reqs[actual] |= set(RE_RN.findall(texto))
    return reqs


def leer_feature(path: Path, raiz: Path) -> list[Escenario]:
    escenarios: list[Escenario] = []
    pendientes: list[str] = []
    rel = path.relative_to(raiz).as_posix()
    for n, linea in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        s = linea.strip()
        if s.startswith("#") or not s:
            continue
        if s.startswith("@"):
            pendientes += [t.lstrip("@") for t in s.split() if t.startswith("@")]
            continue
        m = RE_ESCENARIO.match(linea)
        if m:
            escenarios.append(Escenario(m.group(2).strip(), rel, n, pendientes))
        pendientes = []
    return escenarios


def leer_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        return list(lector.fieldnames or []), list(lector)


def lista(valor: str) -> set[str]:
    return {v.strip() for v in (valor or "").split(";") if v.strip()}


def reglas_definidas(propuesta: Path) -> set[str]:
    if not propuesta.exists():
        return set()
    return set(re.findall(r"^- (RN-\d{2}):", propuesta.read_text(encoding="utf-8"), re.M))


def auditar(raiz: Path, specs: Path) -> tuple[list[Hallazgo], list[dict[str, str]], dict]:
    h: list[Hallazgo] = []
    filas_todas: list[dict[str, str]] = []
    rn_validas = reglas_definidas(raiz / "docs/plan/propuesta.md")
    rn_usadas: set[str] = set()
    resumen = {}

    for ctx_dir in sorted(p for p in specs.iterdir() if p.is_dir()):
        req_md = ctx_dir / "requirements.md"
        rtm_ctx = ctx_dir / "traceability.csv"
        features = sorted(ctx_dir.glob("*.feature"))
        if not (req_md.exists() or rtm_ctx.exists() or features):
            h.append(Hallazgo("AVISO", "CONTEXTO_SIN_SPECS", f"`{ctx_dir.name}`: aún no tiene requirements.md, .feature ni traceability.csv"))
            continue

        reqs = leer_requisitos(req_md) if req_md.exists() else {}
        escenarios = [e for f in features for e in leer_feature(f, raiz)]
        cols, filas = leer_csv(rtm_ctx) if rtm_ctx.exists() else ([], [])
        resumen[ctx_dir.name] = (len(reqs), len(escenarios), len(filas))

        for nombre, existe in (("requirements.md", req_md.exists()), ("traceability.csv", rtm_ctx.exists()), ("*.feature", bool(features))):
            if not existe:
                h.append(Hallazgo("ERROR", "ARCHIVO_FALTANTE", f"`{ctx_dir.name}`: falta {nombre}"))
        if rtm_ctx.exists() and cols != COLUMNAS:
            h.append(Hallazgo("ERROR", "COLUMNAS_RTM", f"`{rtm_ctx.relative_to(raiz).as_posix()}`: columnas {cols}; se esperan {COLUMNAS}"))

        # Escenarios: etiquetas obligatorias y unicidad de ESC
        por_esc: dict[str, Escenario] = {}
        for e in escenarios:
            ref = f"`{e.archivo}:{e.linea}` «{e.titulo}»"
            if not e.reqs:
                h.append(Hallazgo("ERROR", "ESCENARIO_SIN_REQUISITO", f"{ref} no tiene etiqueta de requisito"))
            if len(e.escs) != 1:
                h.append(Hallazgo("ERROR", "ESCENARIO_SIN_ID", f"{ref} debe tener exactamente una etiqueta @ESC-XXX-NN (tiene {len(e.escs)})"))
            for esc in e.escs:
                if esc in por_esc:
                    h.append(Hallazgo("ERROR", "ESC_DUPLICADO", f"{esc} se repite en {ref} y en línea {por_esc[esc].linea}"))
                por_esc[esc] = e
            for r in e.reqs - reqs.keys():
                h.append(Hallazgo("ERROR", "ETIQUETA_HUERFANA", f"{ref} apunta a {r}, que no existe en requirements.md"))
            for rn in e.reglas:
                rn_usadas.add(rn)
                if rn_validas and rn not in rn_validas:
                    h.append(Hallazgo("ERROR", "REGLA_INEXISTENTE", f"{ref} usa {rn}, que no está en propuesta.md §7"))

        # Requisitos vs escenarios
        for r in sorted(reqs):
            if not any(r in e.reqs for e in escenarios):
                h.append(Hallazgo("ERROR", "REQUISITO_SIN_ESCENARIO", f"{r} no tiene escenarios"))

        # RTM del contexto vs requisitos y escenarios
        ids_rtm = [f["id"] for f in filas]
        for dup in sorted({i for i in ids_rtm if ids_rtm.count(i) > 1}):
            h.append(Hallazgo("ERROR", "RTM_ID_DUPLICADO", f"{dup} aparece más de una vez en traceability.csv de `{ctx_dir.name}`"))
        for r in sorted(reqs.keys() - set(ids_rtm)):
            h.append(Hallazgo("ERROR", "REQUISITO_SIN_RTM", f"{r} no está en traceability.csv de `{ctx_dir.name}`"))
        for fila in filas:
            rid = fila["id"]
            if rid not in reqs:
                h.append(Hallazgo("ERROR", "RTM_HUERFANA", f"La fila {rid} no corresponde a ningún requisito de requirements.md"))
                continue
            esperados = {esc for esc, e in por_esc.items() if rid in e.reqs}
            declarados = lista(fila["escenarios_bdd"])
            for esc in sorted(declarados - esperados):
                h.append(Hallazgo("ERROR", "RTM_ESCENARIO_INVALIDO", f"{rid} lista {esc}, que no existe o no está etiquetado con {rid}"))
            for esc in sorted(esperados - declarados):
                h.append(Hallazgo("ERROR", "RTM_ESCENARIO_FALTANTE", f"{rid} no lista {esc}, que sí está etiquetado con {rid}"))
            rn_rtm = lista(fila["reglas_negocio"])
            if rn_rtm != reqs[rid]:
                h.append(Hallazgo("ERROR", "RTM_REGLAS_DIFIEREN", f"{rid}: RTM {sorted(rn_rtm)} vs requirements.md {sorted(reqs[rid])}"))
            rn_escenarios = set().union(*(por_esc[e].reglas for e in esperados & por_esc.keys())) if esperados else set()
            for rn in sorted(rn_rtm - rn_escenarios):
                h.append(Hallazgo("AVISO", "REGLA_SIN_ESCENARIO", f"{rid} declara {rn}, pero ninguno de sus escenarios lleva @{rn}"))
            for rn in rn_rtm:
                rn_usadas.add(rn)
            archivos = {por_esc[e].archivo for e in esperados if e in por_esc}
            if archivos and fila["archivo_feature"] not in archivos:
                h.append(Hallazgo("ERROR", "RTM_ARCHIVO_FEATURE", f"{rid}: archivo_feature `{fila['archivo_feature']}` no coincide con {sorted(archivos)}"))
            ctx_id = rid.split("-")[1]
            if fila["bounded_context"] != ctx_id:
                h.append(Hallazgo("ERROR", "RTM_CONTEXTO", f"{rid}: bounded_context `{fila['bounded_context']}` debería ser `{ctx_id}`"))
            esperado_tipo = rid.split("-")[0]
            if fila["tipo"] != esperado_tipo:
                h.append(Hallazgo("ERROR", "RTM_TIPO", f"{rid}: tipo `{fila['tipo']}` debería ser `{esperado_tipo}`"))
        filas_todas += filas

    for rn in sorted(rn_validas - rn_usadas):
        h.append(Hallazgo("AVISO", "REGLA_NO_CUBIERTA", f"{rn} no está cubierta por ningún requisito ni escenario de los contextos con specs"))

    # RTM consolidada
    consolidada = specs / "rtm.csv"
    if consolidada.exists():
        cols, filas_c = leer_csv(consolidada)
        if cols != COLUMNAS:
            h.append(Hallazgo("ERROR", "COLUMNAS_RTM", f"`docs/specs/rtm.csv`: columnas {cols}"))
        clave = lambda f: tuple(f.get(c, "") for c in COLUMNAS)
        en_ctx, en_cons = {clave(f) for f in filas_todas}, {clave(f) for f in filas_c}
        for f in sorted(en_ctx - en_cons):
            h.append(Hallazgo("AVISO", "CONSOLIDADA_DESACTUALIZADA", f"{f[0]} falta o difiere en docs/specs/rtm.csv"))
        for f in sorted(en_cons - en_ctx):
            h.append(Hallazgo("AVISO", "CONSOLIDADA_SOBRANTE", f"{f[0]} está en docs/specs/rtm.csv pero no así en ningún traceability.csv"))
    return h, filas_todas, resumen


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".", help="raíz del repositorio")
    ap.add_argument("--specs", default="docs/specs")
    ap.add_argument("--write", action="store_true", help="regenera docs/specs/rtm.csv si no hay errores")
    args = ap.parse_args()
    raiz = Path(args.root).resolve()
    specs = (raiz / args.specs).resolve()

    hallazgos, filas, resumen = auditar(raiz, specs)
    errores = [x for x in hallazgos if x.nivel == "ERROR"]
    avisos = [x for x in hallazgos if x.nivel == "AVISO"]

    print("# Reporte rtm-auditor\n")
    print("| Contexto | Requisitos | Escenarios | Filas RTM |\n|---|---|---|---|")
    for ctx, (r, e, f) in resumen.items():
        print(f"| {ctx} | {r} | {e} | {f} |")
    print(f"\n**Errores:** {len(errores)} · **Avisos:** {len(avisos)}\n")
    for x in errores + avisos:
        print(f"- **{x.nivel}** `{x.codigo}`: {x.detalle}")

    if args.write:
        if errores:
            print("\nNo se escribió docs/specs/rtm.csv: corrige primero los errores.")
            return 1
        orden = lambda f: (f["bounded_context"], f["tipo"] != "RF", f["id"])
        with (specs / "rtm.csv").open("w", encoding="utf-8", newline="") as out:
            w = csv.DictWriter(out, fieldnames=COLUMNAS, lineterminator="\n")
            w.writeheader()
            w.writerows(sorted(filas, key=orden))
        print(f"\nSe escribió docs/specs/rtm.csv con {len(filas)} filas.")
    return 1 if errores else 0


if __name__ == "__main__":
    raise SystemExit(main())
