from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

import typer


def load_json_body(*, body: Optional[str], body_file: Optional[Path]) -> Any:
    if body is not None and body_file is not None:
        raise typer.BadParameter("Use only one of --body or --body-file.")
    if body_file is not None:
        raw = body_file.read_text(encoding="utf-8")
        return json.loads(raw)
    if body is not None:
        return json.loads(body)
    raise typer.BadParameter("Provide --body JSON string or --body-file path.")


def optional_json_body(*, body: Optional[str], body_file: Optional[Path]) -> Optional[Any]:
    if body is None and body_file is None:
        return None
    return load_json_body(body=body, body_file=body_file)


def parse_csv_list(value: Optional[str]) -> Optional[list[str]]:
    if value is None or value == "":
        return None
    return [p.strip() for p in value.split(",") if p.strip()]
