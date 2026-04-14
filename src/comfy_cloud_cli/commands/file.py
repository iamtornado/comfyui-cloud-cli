from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from comfy_cloud_cli.dispatch import run_http

app = typer.Typer(help="Legacy file endpoints: view, uploads, mask layers.")


@app.command("view")
def file_view(
    ctx: typer.Context,
    filename: str = typer.Option(..., "--filename", help="Required file name"),
    subfolder: Optional[str] = typer.Option(None, "--subfolder"),
    file_type: Optional[str] = typer.Option(None, "--type", help="output|input|temp"),
    fullpath: Optional[str] = typer.Option(None, "--fullpath"),
    format: Optional[str] = typer.Option(None, "--format"),
    frame_rate: Optional[int] = typer.Option(None, "--frame-rate"),
    workflow: Optional[str] = typer.Option(None, "--workflow"),
    timestamp: Optional[int] = typer.Option(None, "--timestamp"),
    channel: Optional[str] = typer.Option(None, "--channel", help="rgb|a|alpha"),
) -> None:
    """GET /api/view — fetch or redirect to an output/input file."""
    params: dict[str, str | int] = {"filename": filename}
    if subfolder is not None:
        params["subfolder"] = subfolder
    if file_type is not None:
        params["type"] = file_type
    if fullpath is not None:
        params["fullpath"] = fullpath
    if format is not None:
        params["format"] = format
    if frame_rate is not None:
        params["frame_rate"] = frame_rate
    if workflow is not None:
        params["workflow"] = workflow
    if timestamp is not None:
        params["timestamp"] = timestamp
    if channel is not None:
        params["channel"] = channel
    run_http(ctx, "GET", "/api/view", params=params)


@app.command("mask-layers")
def mask_layers(
    ctx: typer.Context,
    filename: str = typer.Option(..., "--filename", help="Hash filename of any mask layer"),
) -> None:
    """GET /api/files/mask-layers — related mask layer filenames."""
    run_http(ctx, "GET", "/api/files/mask-layers", params={"filename": filename})


@app.command("upload-image")
def upload_image(
    ctx: typer.Context,
    image: Path = typer.Option(..., "--image", exists=True, readable=True),
    overwrite: Optional[str] = typer.Option(None, "--overwrite"),
    subfolder: Optional[str] = typer.Option(None, "--subfolder"),
    file_type: Optional[str] = typer.Option(None, "--type"),
) -> None:
    """POST /api/upload/image — multipart image upload."""
    files = {"image": (image.name, image.read_bytes(), "application/octet-stream")}
    data: list[tuple[str, str]] = []
    if overwrite is not None:
        data.append(("overwrite", overwrite))
    if subfolder is not None:
        data.append(("subfolder", subfolder))
    if file_type is not None:
        data.append(("type", file_type))
    run_http(ctx, "POST", "/api/upload/image", files=files, data=data or None)


@app.command("upload-mask")
def upload_mask(
    ctx: typer.Context,
    image: Path = typer.Option(..., "--image", exists=True, readable=True),
    original_ref: str = typer.Option(..., "--original-ref", help="JSON string for original image ref"),
) -> None:
    """POST /api/upload/mask — multipart mask upload."""
    files = {"image": (image.name, image.read_bytes(), "application/octet-stream")}
    data = [("original_ref", original_ref)]
    run_http(ctx, "POST", "/api/upload/mask", files=files, data=data)
