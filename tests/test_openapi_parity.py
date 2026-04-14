from __future__ import annotations

from pathlib import Path

import yaml

from comfy_cloud_cli.openapi_coverage import OPENAPI_HTTP_OPERATIONS

REPO_ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = REPO_ROOT / "docs" / "openapi-cloud.yaml"


def _operations_from_openapi(spec: dict) -> set[tuple[str, str]]:
    out: set[tuple[str, str]] = set()
    for path, item in spec["paths"].items():
        if not isinstance(item, dict):
            continue
        for method, meta in item.items():
            if method.startswith("x-"):
                continue
            if method.lower() not in ("get", "post", "put", "delete", "head", "patch", "options"):
                continue
            if not isinstance(meta, dict):
                continue
            out.add((method.upper(), path))
    return out


def test_openapi_spec_matches_tracked_operations() -> None:
    spec = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
    parsed = _operations_from_openapi(spec)
    assert parsed == set(OPENAPI_HTTP_OPERATIONS)
