from __future__ import annotations

import base64
import json
import sys
from typing import Any, Optional

import httpx


def _json_default(obj: Any) -> Any:
    if isinstance(obj, httpx.Headers):
        return dict(obj)
    raise TypeError


def emit_raw_text(text: str) -> None:
    sys.stdout.write(text)
    if not text.endswith("\n"):
        sys.stdout.write("\n")


def emit_raw_bytes(data: bytes) -> None:
    sys.stdout.buffer.write(data)


def emit_json(data: Any) -> None:
    sys.stdout.write(json.dumps(data, indent=2, default=_json_default, ensure_ascii=False))
    sys.stdout.write("\n")


def wrap_response(
    *,
    ok: bool,
    status_code: int,
    headers: httpx.Headers,
    data: Any = None,
    error: Any = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "ok": ok,
        "status_code": status_code,
        "headers": {k.lower(): v for k, v in headers.multi_items()},
    }
    if data is not None:
        out["data"] = data
    if error is not None:
        out["error"] = error
    return out


def maybe_parse_json_error(content: bytes) -> Any:
    try:
        return json.loads(content.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return content.decode("utf-8", errors="replace")


def binary_payload_info(content: bytes, content_type: Optional[str]) -> dict[str, Any]:
    return {
        "encoding": "base64",
        "content_type": content_type,
        "size": len(content),
        "base64": base64.b64encode(content).decode("ascii"),
    }
