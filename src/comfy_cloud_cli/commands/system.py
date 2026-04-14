from __future__ import annotations

import typer

from comfy_cloud_cli.dispatch import run_http

app = typer.Typer(help="System diagnostics.")


@app.command("stats")
def system_stats(ctx: typer.Context) -> None:
    """GET /api/system_stats — version, devices, resource stats."""
    run_http(ctx, "GET", "/api/system_stats")
