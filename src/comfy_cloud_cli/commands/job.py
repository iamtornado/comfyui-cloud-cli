from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from comfy_cloud_cli.cli_utils import load_json_body
from comfy_cloud_cli.dispatch import run_http

app = typer.Typer(help="Jobs, queue, history, interrupt, job status.")


@app.command("history-manage")
def history_manage(
    ctx: typer.Context,
    body: Optional[str] = typer.Option(None, "--body"),
    body_file: Optional[Path] = typer.Option(None, "--body-file", exists=True),
) -> None:
    """POST /api/history — clear history or delete specific job IDs."""
    payload = load_json_body(body=body, body_file=body_file)
    run_http(ctx, "POST", "/api/history", json_body=payload)


@app.command("history-v2-list")
def history_v2_list(
    ctx: typer.Context,
    max_items: Optional[int] = typer.Option(None, "--max-items"),
    offset: Optional[int] = typer.Option(None, "--offset"),
) -> None:
    """GET /api/history_v2 — paginated execution history."""
    params: dict[str, int] = {}
    if max_items is not None:
        params["max_items"] = max_items
    if offset is not None:
        params["offset"] = offset
    run_http(ctx, "GET", "/api/history_v2", params=params or None)


@app.command("history-v2-get")
def history_v2_get(
    ctx: typer.Context,
    prompt_id: str = typer.Argument(..., help="Prompt id"),
) -> None:
    """GET /api/history_v2/{prompt_id} — history for one prompt."""
    run_http(ctx, "GET", f"/api/history_v2/{prompt_id}")


@app.command("jobs-list")
def jobs_list(
    ctx: typer.Context,
    status: Optional[str] = typer.Option(None, "--status", help="Comma-separated statuses"),
    workflow_id: Optional[str] = typer.Option(None, "--workflow-id"),
    output_type: Optional[str] = typer.Option(None, "--output-type", help="image|video|audio"),
    sort_by: Optional[str] = typer.Option(None, "--sort-by", help="create_time|execution_time"),
    sort_order: Optional[str] = typer.Option(None, "--sort-order", help="asc|desc"),
    offset: Optional[int] = typer.Option(None, "--offset"),
    limit: Optional[int] = typer.Option(None, "--limit"),
) -> None:
    """GET /api/jobs — list jobs with filters."""
    params: dict[str, str | int] = {}
    if status is not None:
        params["status"] = status
    if workflow_id is not None:
        params["workflow_id"] = workflow_id
    if output_type is not None:
        params["output_type"] = output_type
    if sort_by is not None:
        params["sort_by"] = sort_by
    if sort_order is not None:
        params["sort_order"] = sort_order
    if offset is not None:
        params["offset"] = offset
    if limit is not None:
        params["limit"] = limit
    run_http(ctx, "GET", "/api/jobs", params=params or None)


@app.command("jobs-get")
def jobs_get(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job UUID"),
) -> None:
    """GET /api/jobs/{job_id} — full job detail."""
    run_http(ctx, "GET", f"/api/jobs/{job_id}")


@app.command("queue-get")
def queue_get(ctx: typer.Context) -> None:
    """GET /api/queue — running and pending queue snapshot."""
    run_http(ctx, "GET", "/api/queue")


@app.command("queue-manage")
def queue_manage(
    ctx: typer.Context,
    body: Optional[str] = typer.Option(None, "--body"),
    body_file: Optional[Path] = typer.Option(None, "--body-file", exists=True),
) -> None:
    """POST /api/queue — cancel pending jobs or clear queue."""
    payload = load_json_body(body=body, body_file=body_file)
    run_http(ctx, "POST", "/api/queue", json_body=payload)


@app.command("interrupt")
def interrupt(ctx: typer.Context) -> None:
    """POST /api/interrupt — interrupt running jobs for the user."""
    run_http(ctx, "POST", "/api/interrupt")


@app.command("job-status")
def job_status(
    ctx: typer.Context,
    job_id: str = typer.Argument(..., help="Job UUID"),
) -> None:
    """GET /api/job/{job_id}/status — lightweight job status."""
    run_http(ctx, "GET", f"/api/job/{job_id}/status")
