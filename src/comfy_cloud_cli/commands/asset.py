from __future__ import annotations

import mimetypes
from pathlib import Path
from typing import Any, Optional

import typer

from comfy_cloud_cli.cli_utils import load_json_body, parse_csv_list
from comfy_cloud_cli.dispatch import run_head, run_http

app = typer.Typer(help="Assets: durable storage, tags, hash helpers.")


@app.command("list")
def assets_list(
    ctx: typer.Context,
    include_tags: Optional[str] = typer.Option(
        None, "--include-tags", help="Comma-separated; assets must have ALL tags"
    ),
    exclude_tags: Optional[str] = typer.Option(None, "--exclude-tags", help="Comma-separated; exclude if ANY match"),
    name_contains: Optional[str] = typer.Option(None, "--name-contains"),
    metadata_filter: Optional[str] = typer.Option(None, "--metadata-filter", help="JSON string filter"),
    limit: Optional[int] = typer.Option(None, "--limit"),
    offset: Optional[int] = typer.Option(None, "--offset"),
    sort: Optional[str] = typer.Option(None, "--sort", help="name|created_at|updated_at|size|last_access_time"),
    order: Optional[str] = typer.Option(None, "--order", help="asc|desc"),
    include_public: Optional[bool] = typer.Option(None, "--include-public/--no-include-public"),
) -> None:
    """GET /api/assets — list assets."""
    params: dict[str, Any] = {}
    if include_tags is not None:
        params["include_tags"] = include_tags
    if exclude_tags is not None:
        params["exclude_tags"] = exclude_tags
    if name_contains is not None:
        params["name_contains"] = name_contains
    if metadata_filter is not None:
        params["metadata_filter"] = metadata_filter
    if limit is not None:
        params["limit"] = limit
    if offset is not None:
        params["offset"] = offset
    if sort is not None:
        params["sort"] = sort
    if order is not None:
        params["order"] = order
    if include_public is not None:
        params["include_public"] = include_public
    run_http(ctx, "GET", "/api/assets", params=params or None)


@app.command("upload-multipart")
def assets_upload_multipart(
    ctx: typer.Context,
    file: Path = typer.Option(..., "--file", exists=True, readable=True, help="File to upload"),
    tags: Optional[str] = typer.Option(None, "--tags", help="Comma-separated tags"),
    asset_uuid: Optional[str] = typer.Option(None, "--id", help="Optional UUID for idempotent create"),
    preview_id: Optional[str] = typer.Option(None, "--preview-id"),
    name: Optional[str] = typer.Option(None, "--name", help="Display name"),
    mime_type: Optional[str] = typer.Option(None, "--mime-type"),
    user_metadata: Optional[str] = typer.Option(None, "--user-metadata", help="JSON string metadata"),
) -> None:
    """POST /api/assets — multipart upload (file field)."""
    content_type = mime_type or mimetypes.guess_type(file.name)[0] or "application/octet-stream"
    files = {"file": (file.name, file.read_bytes(), content_type)}
    data: list[tuple[str, str]] = []
    if tags:
        for t in parse_csv_list(tags) or []:
            data.append(("tags", t))
    if asset_uuid:
        data.append(("id", asset_uuid))
    if preview_id:
        data.append(("preview_id", preview_id))
    if name:
        data.append(("name", name))
    if mime_type:
        data.append(("mime_type", mime_type))
    if user_metadata:
        data.append(("user_metadata", user_metadata))
    run_http(ctx, "POST", "/api/assets", files=files, data=data or None)


@app.command("upload-json")
def assets_upload_json(
    ctx: typer.Context,
    body: Optional[str] = typer.Option(None, "--body"),
    body_file: Optional[Path] = typer.Option(None, "--body-file", exists=True),
) -> None:
    """POST /api/assets — JSON body (URL import: url + name, etc.)."""
    payload = load_json_body(body=body, body_file=body_file)
    run_http(ctx, "POST", "/api/assets", json_body=payload)


@app.command("from-hash")
def assets_from_hash(
    ctx: typer.Context,
    body: Optional[str] = typer.Option(None, "--body"),
    body_file: Optional[Path] = typer.Option(None, "--body-file", exists=True),
) -> None:
    """POST /api/assets/from-hash — create asset reference from existing hash."""
    payload = load_json_body(body=body, body_file=body_file)
    run_http(ctx, "POST", "/api/assets/from-hash", json_body=payload)


@app.command("remote-metadata")
def assets_remote_metadata(
    ctx: typer.Context,
    url: str = typer.Option(..., "--url", help="Remote download URL"),
) -> None:
    """GET /api/assets/remote-metadata — probe remote URL metadata."""
    run_http(ctx, "GET", "/api/assets/remote-metadata", params={"url": url})


@app.command("download")
def assets_download(
    ctx: typer.Context,
    body: Optional[str] = typer.Option(None, "--body"),
    body_file: Optional[Path] = typer.Option(None, "--body-file", exists=True),
) -> None:
    """POST /api/assets/download — start background download (HF/Civitai)."""
    payload = load_json_body(body=body, body_file=body_file)
    run_http(ctx, "POST", "/api/assets/download", json_body=payload)


@app.command("get")
def assets_get(
    ctx: typer.Context,
    asset_id: str = typer.Argument(..., metavar="ASSET_ID", help="Asset UUID"),
) -> None:
    """GET /api/assets/{id} — asset details."""
    run_http(ctx, "GET", f"/api/assets/{asset_id}")


@app.command("update")
def assets_update(
    ctx: typer.Context,
    asset_id: str = typer.Argument(..., metavar="ASSET_ID"),
    body: Optional[str] = typer.Option(None, "--body"),
    body_file: Optional[Path] = typer.Option(None, "--body-file", exists=True),
) -> None:
    """PUT /api/assets/{id} — update metadata."""
    payload = load_json_body(body=body, body_file=body_file)
    run_http(ctx, "PUT", f"/api/assets/{asset_id}", json_body=payload)


@app.command("delete")
def assets_delete(
    ctx: typer.Context,
    asset_id: str = typer.Argument(..., metavar="ASSET_ID"),
) -> None:
    """DELETE /api/assets/{id} — delete asset."""
    run_http(ctx, "DELETE", f"/api/assets/{asset_id}")


@app.command("tags-add")
def assets_tags_add(
    ctx: typer.Context,
    asset_id: str = typer.Argument(..., metavar="ASSET_ID"),
    body: Optional[str] = typer.Option(None, "--body"),
    body_file: Optional[Path] = typer.Option(None, "--body-file", exists=True),
) -> None:
    """POST /api/assets/{id}/tags — add tags."""
    payload = load_json_body(body=body, body_file=body_file)
    run_http(ctx, "POST", f"/api/assets/{asset_id}/tags", json_body=payload)


@app.command("tags-remove")
def assets_tags_remove(
    ctx: typer.Context,
    asset_id: str = typer.Argument(..., metavar="ASSET_ID"),
    body: Optional[str] = typer.Option(None, "--body"),
    body_file: Optional[Path] = typer.Option(None, "--body-file", exists=True),
) -> None:
    """DELETE /api/assets/{id}/tags — remove tags (JSON body)."""
    payload = load_json_body(body=body, body_file=body_file)
    run_http(ctx, "DELETE", f"/api/assets/{asset_id}/tags", json_body=payload)


@app.command("tags-list")
def tags_list(
    ctx: typer.Context,
    prefix: Optional[str] = typer.Option(None, "--prefix"),
    limit: Optional[int] = typer.Option(None, "--limit"),
    offset: Optional[int] = typer.Option(None, "--offset"),
    order: Optional[str] = typer.Option(None, "--order", help="count_desc|name_asc"),
    include_zero: Optional[bool] = typer.Option(None, "--include-zero/--no-include-zero"),
    include_public: Optional[bool] = typer.Option(None, "--include-public/--no-include-public"),
) -> None:
    """GET /api/tags — list tags used across assets."""
    params: dict[str, Any] = {}
    if prefix is not None:
        params["prefix"] = prefix
    if limit is not None:
        params["limit"] = limit
    if offset is not None:
        params["offset"] = offset
    if order is not None:
        params["order"] = order
    if include_zero is not None:
        params["include_zero"] = include_zero
    if include_public is not None:
        params["include_public"] = include_public
    run_http(ctx, "GET", "/api/tags", params=params or None)


@app.command("tags-refine")
def tags_refine(
    ctx: typer.Context,
    include_tags: Optional[str] = typer.Option(None, "--include-tags"),
    exclude_tags: Optional[str] = typer.Option(None, "--exclude-tags"),
    name_contains: Optional[str] = typer.Option(None, "--name-contains"),
    metadata_filter: Optional[str] = typer.Option(None, "--metadata-filter"),
    limit: Optional[int] = typer.Option(None, "--limit"),
    include_public: Optional[bool] = typer.Option(None, "--include-public/--no-include-public"),
) -> None:
    """GET /api/assets/tags/refine — tag histogram for filtered assets."""
    params: dict[str, Any] = {}
    if include_tags is not None:
        params["include_tags"] = include_tags
    if exclude_tags is not None:
        params["exclude_tags"] = exclude_tags
    if name_contains is not None:
        params["name_contains"] = name_contains
    if metadata_filter is not None:
        params["metadata_filter"] = metadata_filter
    if limit is not None:
        params["limit"] = limit
    if include_public is not None:
        params["include_public"] = include_public
    run_http(ctx, "GET", "/api/assets/tags/refine", params=params or None)


@app.command("hash-exists")
def hash_exists(
    ctx: typer.Context,
    content_hash: str = typer.Argument(..., metavar="HASH", help="blake3:... hex digest"),
) -> None:
    """HEAD /api/assets/hash/{hash} — check if content exists."""
    run_head(ctx, f"/api/assets/hash/{content_hash}")
