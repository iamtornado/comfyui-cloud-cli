from __future__ import annotations

import typer

from comfy_cloud_cli.dispatch import run_http

app = typer.Typer(help="Experimental model catalog endpoints.")


@app.command("folders")
def model_folders(ctx: typer.Context) -> None:
    """GET /api/experiment/models — list model folders."""
    run_http(ctx, "GET", "/api/experiment/models")


@app.command("list")
def model_list(
    ctx: typer.Context,
    folder: str = typer.Argument(..., help="Folder name, e.g. checkpoints"),
) -> None:
    """GET /api/experiment/models/{folder} — models in folder."""
    run_http(ctx, "GET", f"/api/experiment/models/{folder}")


@app.command("preview")
def model_preview(
    ctx: typer.Context,
    folder: str = typer.Argument(...),
    path_index: int = typer.Argument(...),
    filename: str = typer.Argument(...),
) -> None:
    """GET /api/experiment/models/preview/{folder}/{path_index}/{filename} — WebP preview."""
    run_http(
        ctx,
        "GET",
        f"/api/experiment/models/preview/{folder}/{path_index}/{filename}",
    )
