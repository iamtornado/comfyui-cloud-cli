from __future__ import annotations

import typer

from comfy_cloud_cli.dispatch import run_http

app = typer.Typer(help="Node metadata and server features.")


@app.command("object-info")
def object_info(ctx: typer.Context) -> None:
    """GET /api/object_info — all node schemas."""
    run_http(ctx, "GET", "/api/object_info")


@app.command("features")
def features(ctx: typer.Context) -> None:
    """GET /api/features — server capability flags."""
    run_http(ctx, "GET", "/api/features")
