from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from comfy_cloud_cli.cli_utils import load_json_body
from comfy_cloud_cli.dispatch import run_http

app = typer.Typer(help="Workflow: submit prompts, templates, subgraphs.")


@app.command("prompt-submit")
def prompt_submit(
    ctx: typer.Context,
    body: Optional[str] = typer.Option(None, "--body", help="JSON string for POST /api/prompt"),
    body_file: Optional[Path] = typer.Option(
        None, "--body-file", exists=True, help="JSON file for POST /api/prompt"
    ),
) -> None:
    """POST /api/prompt — submit a workflow for execution."""
    payload = load_json_body(body=body, body_file=body_file)
    run_http(ctx, "POST", "/api/prompt", json_body=payload)


@app.command("prompt-get")
def prompt_get(ctx: typer.Context) -> None:
    """GET /api/prompt — current prompt / queue exec info."""
    run_http(ctx, "GET", "/api/prompt")


@app.command("templates-get")
def templates_get(ctx: typer.Context) -> None:
    """GET /api/workflow_templates — list workflow templates."""
    run_http(ctx, "GET", "/api/workflow_templates")


@app.command("global-subgraphs-list")
def global_subgraphs_list(ctx: typer.Context) -> None:
    """GET /api/global_subgraphs — list global subgraph blueprints."""
    run_http(ctx, "GET", "/api/global_subgraphs")


@app.command("global-subgraphs-get")
def global_subgraphs_get(
    ctx: typer.Context,
    subgraph_id: str = typer.Argument(..., metavar="ID", help="Subgraph blueprint id"),
) -> None:
    """GET /api/global_subgraphs/{id} — fetch one subgraph blueprint."""
    run_http(ctx, "GET", f"/api/global_subgraphs/{subgraph_id}")
