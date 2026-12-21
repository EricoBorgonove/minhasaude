#!/usr/bin/env python3
"""Refina docs/api/openapi.json com as operações implementadas de um prefixo (tarefa dona).

Uso: python3 infrastructure/scripts/refine_openapi.py gerado.json /auth/ [/outro/ ...]

- `gerado.json` vem de `manage.py spectacular --format openapi-json --fail-on-warn`;
- só os caminhos dos prefixos indicados são substituídos; o resto do contrato preliminar fica intacto;
- respostas de erro sem corpo passam a referenciar `#/components/schemas/Error`;
- operações mutáveis com cookie de sessão documentam o cabeçalho X-CSRFToken.
"""

import json
import sys
from pathlib import Path

CONTRACT = Path(__file__).resolve().parents[2] / "docs" / "api" / "openapi.json"
PREFIX = "/api/v1"
MUTATING = {"post", "put", "patch", "delete"}
ERROR_CONTENT = {"application/json": {"schema": {"$ref": "#/components/schemas/Error"}}}
CSRF_HEADER = {
    "name": "X-CSRFToken",
    "in": "header",
    "required": True,
    "schema": {"type": "string"},
    "description": "Token do cookie csrftoken (obtido em GET /auth/providers ou /auth/me).",
}
NO_CSRF = {"post_auth_oauth_provider_callback"}  # form_post cross-site protegido por state/nonce


def refs(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref" and isinstance(value, str):
                yield value.rsplit("/", 1)[-1]
            else:
                yield from refs(value)
    elif isinstance(node, list):
        for item in node:
            yield from refs(item)


def transform(path, method, op, previous):
    out = {
        "operationId": op["operationId"],
        "summary": (previous or {}).get("summary") or f"{op['tags'][0]} {method.upper()} {path.lstrip('/')}",
        "tags": op["tags"],
        "security": op.get("security", []),
    }
    params = list(op.get("parameters", []))
    if method in MUTATING and op["operationId"] not in NO_CSRF:
        params.append(CSRF_HEADER)
    if params:
        out["parameters"] = params
    if "requestBody" in op:
        out["requestBody"] = op["requestBody"]
    responses = {}
    for code, resp in sorted(op["responses"].items()):
        resp = dict(resp)
        if int(code) >= 400 and "content" not in resp:
            resp = {"description": "Erro padronizado", "content": ERROR_CONTENT}
        elif code in {"302", "303"}:
            resp["headers"] = {"Location": {"schema": {"type": "string", "format": "uri"}}}
        responses[code] = resp
    out["responses"] = responses
    return out


def main(generated_path, *prefixes):
    generated = json.loads(Path(generated_path).read_text(encoding="utf-8"))
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    owned = {}
    for full_path, item in generated["paths"].items():
        path = full_path.removeprefix(PREFIX)
        if not path.startswith(prefixes):
            continue
        previous = contract["paths"].get(path, {})
        owned[path] = {
            method: transform(path, method, op, previous.get(method))
            for method, op in item.items()
            if method in {"get", *MUTATING}
        }
    for path in [p for p in contract["paths"] if p.startswith(prefixes)]:
        if path not in owned:
            print(f"aviso: {path} do contrato preliminar não implementado; mantido", file=sys.stderr)
    contract["paths"].update(owned)

    schemas = contract["components"]["schemas"]
    pending = set(refs(owned))
    while pending:
        name = pending.pop()
        if name in generated["components"]["schemas"] and name not in {"Error"}:
            schema = generated["components"]["schemas"][name]
            if schemas.get(name) != schema:
                schemas[name] = schema
                pending |= set(refs(schema))
    CONTRACT.write_text(json.dumps(contract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(owned)} caminhos refinados")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], *tuple(sys.argv[2:]))
