from __future__ import annotations

from pathlib import Path
from typing import Optional
from urllib.parse import quote

import typer

from comfy_cloud_cli.dispatch import run_http, run_http_text_ok

app = typer.Typer(help="User profile and userdata files.")


@app.command("me")
def user_me(ctx: typer.Context) -> None:
    """GET /api/user — current user."""
    run_http(ctx, "GET", "/api/user")


@app.command("userdata-list")
def userdata_list(
    ctx: typer.Context,
    list_dir: str = typer.Option(
        ...,
        "--dir",
        help='Directory path with trailing slash, e.g. "workflows/"',
    ),
    recurse: Optional[bool] = typer.Option(None, "--recurse/--no-recurse"),
    split: Optional[bool] = typer.Option(None, "--split"),
    full_info: Optional[bool] = typer.Option(None, "--full-info"),
) -> None:
    """GET /api/userdata — list files under a userdata directory."""
    params: dict[str, str | bool] = {"dir": list_dir}
    if recurse is not None:
        params["recurse"] = recurse
    if split is not None:
        params["split"] = split
    if full_info is not None:
        params["full_info"] = full_info
    run_http(ctx, "GET", "/api/userdata", params=params)


@app.command("userdata-get")
def userdata_get(
    ctx: typer.Context,
    rel_path: str = typer.Argument(..., metavar="PATH", help="Relative userdata path; slashes preserved"),
) -> None:
    """GET /api/userdata/{file} — download userdata file (octet-stream or JSON envelope)."""
    enc = quote(rel_path, safe="/")
    run_http_text_ok(ctx, "GET", f"/api/userdata/{enc}")


@app.command("userdata-upload")
def userdata_upload(
    ctx: typer.Context,
    rel_path: str = typer.Argument(..., metavar="PATH", help="Target relative path within userdata"),
    body_file: Path = typer.Option(..., "--body-file", exists=True, readable=True, help="Raw bytes to upload"),
    overwrite: Optional[str] = typer.Option(None, "--overwrite", help="true|false"),
    full_info: Optional[str] = typer.Option(None, "--full-info", help="true|false"),
) -> None:
    """POST /api/userdata/{file} — upload octet-stream body."""
    params: dict[str, str] = {}
    if overwrite is not None:
        params["overwrite"] = overwrite
    if full_info is not None:
        params["full_info"] = full_info
    content = body_file.read_bytes()
    enc = quote(rel_path, safe="/")
    run_http_text_ok(
        ctx,
        "POST",
        f"/api/userdata/{enc}",
        params=params or None,
        content=content,
        headers={"content-type": "application/octet-stream"},
    )


@app.command("userdata-delete")
def userdata_delete(
    ctx: typer.Context,
    rel_path: str = typer.Argument(..., metavar="PATH", help="Relative path to delete"),
) -> None:
    """DELETE /api/userdata/{file}."""
    enc = quote(rel_path, safe="/")
    run_http_text_ok(ctx, "DELETE", f"/api/userdata/{enc}")
