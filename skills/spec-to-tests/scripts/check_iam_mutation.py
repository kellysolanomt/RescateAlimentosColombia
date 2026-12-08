"""Comprueba sensibilidad de ESC-IAM-07 sin modificar la feature versionada."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    raiz = Path(__file__).resolve().parents[3]
    fuente = raiz / "docs/specs/identity-access/scenarios.feature"
    original = fuente.read_text(encoding="utf-8")
    esperado = 'Dado una sesión que expira a las "2026-11-30T15:30:00Z"'
    if original.count(esperado) != 1:
        print("No se encuentra el paso único esperado; revisar selección antes de sembrar.")
        return 2
    with tempfile.TemporaryDirectory(prefix="iam-bdd-mutacion-") as temporal:
        copia = Path(temporal) / "scenarios.feature"
        copia.write_text(
            original.replace(esperado, esperado.replace("15:30:00", "15:29:59")), encoding="utf-8"
        )
        entorno = os.environ.copy()
        entorno["IAM_BDD_FEATURE"] = str(copia)
        resultado = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "tests/identity_access/bdd",
                "-k",
                "esc_iam_07",
                "--strict-markers",
                "-q",
                "-p",
                "no:cacheprovider",
                "--tb=short",
            ],
            cwd=raiz,
            env=entorno,
            text=True,
            capture_output=True,
            check=False,
            timeout=60,
        )
    print(resultado.stdout)
    if (
        resultado.returncode == 1
        and "AssertionError" in resultado.stdout
        and "1 failed" in resultado.stdout
    ):
        print("DETECTADA: expectativa temporal incorrecta; fuente original intacta.")
        return 0
    print("La ejecución no acreditó la detección esperada.")
    print(resultado.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
