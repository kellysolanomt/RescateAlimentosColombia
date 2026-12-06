"""Compara operaciones HTTP y campos obligatorios del cuerpo JSON en OpenAPI."""
import argparse
import json
from pathlib import Path

METHODS = {"get", "post", "put", "patch", "delete", "head", "options", "trace"}


def resolve(document, value):
    visited = set()
    while "$ref" in value:
        reference = value["$ref"]
        if not reference.startswith("#/") or reference in visited:
            raise ValueError(f"Referencia no compatible: {reference}")
        visited.add(reference)
        value = document
        for segment in reference[2:].split("/"):
            value = value[segment.replace("~1", "/").replace("~0", "~")]
    return value


def operations(document, prefix):
    return {
        (method.upper(), path): operation
        for path, item in document["paths"].items()
        if path == prefix or path.startswith(prefix.rstrip("/") + "/")
        for method, operation in resolve(document, item).items()
        if method in METHODS
    }


def json_body(document, operation):
    if "requestBody" not in operation:
        return False, False, set(), {}
    body = resolve(document, operation["requestBody"])
    media = body["content"].get("application/json")
    if media is None:
        return False, False, set(), {}
    schema = resolve(document, media["schema"])
    if any(key in schema for key in ("allOf", "anyOf", "oneOf")):
        raise ValueError("La composición de esquemas requiere revisión adicional")
    properties = schema.get("properties", {})
    return True, body.get("required", False), set(schema.get("required", [])), properties


def allowed_values(document, schema):
    schema = resolve(document, schema)
    if "const" in schema:
        values = [schema["const"]]
    elif "enum" in schema:
        values = schema["enum"]
    else:
        return None
    return {json.dumps(value, sort_keys=True) for value in values}


def compare(expected, observed, prefix):
    baseline = operations(expected, prefix)
    actual = operations(observed, prefix)
    if not baseline:
        raise ValueError(f"El contrato base no contiene operaciones bajo {prefix}")
    findings = []
    for method, path in sorted(baseline.keys() - actual.keys()):
        findings.append(f"Operación faltante: {method} {path}")
    for method, path in sorted(actual.keys() - baseline.keys()):
        findings.append(f"Operación inesperada: {method} {path}")
    for method, path in sorted(baseline.keys() & actual.keys()):
        before = json_body(expected, baseline[method, path])
        after = json_body(observed, actual[method, path])
        label = f"{method} {path}"
        if before[:2] != after[:2]:
            findings.append(f"{label}: cambió la presencia u obligatoriedad del cuerpo JSON")
        for field in sorted(before[2] - after[2]):
            findings.append(f"{label}: campo obligatorio faltante: {field}")
        for field in sorted(after[2] - before[2]):
            findings.append(f"{label}: campo obligatorio inesperado: {field}")
        for field in sorted(before[3].keys() & after[3].keys()):
            allowed_before = allowed_values(expected, before[3][field])
            allowed_after = allowed_values(observed, after[3][field])
            if allowed_before != allowed_after:
                findings.append(f"{label}: cambiaron los valores permitidos de {field}")
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected", type=Path)
    parser.add_argument("observed", type=Path)
    parser.add_argument("--prefix", required=True, help="Ruta raíz del contexto")
    args = parser.parse_args()
    try:
        expected = json.loads(args.expected.read_text(encoding="utf-8-sig"))
        observed = json.loads(args.observed.read_text(encoding="utf-8-sig"))
        findings = compare(expected, observed, args.prefix)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Comparación incompleta: {error}\n")
    for finding in findings:
        print(finding)
    print(f"Diferencias: {len(findings)}")
    return int(bool(findings))


if __name__ == "__main__":
    raise SystemExit(main())
