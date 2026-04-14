from __future__ import annotations

from typing import Optional

import typer
from dotenv import load_dotenv

from comfy_cloud_cli.client import ComfyCloudClient
from comfy_cloud_cli.commands import asset, file, job, model, node, system, user, workflow
from comfy_cloud_cli.config import Settings
from comfy_cloud_cli.state import AppState

app = typer.Typer(
    name="comfycloud",
    help="Comfy Cloud HTTP API CLI (OpenAPI parity, agent-friendly JSON output).",
    add_completion=False,
)


@app.callback()
def _root(
    ctx: typer.Context,
    api_key: Optional[str] = typer.Option(
        None,
        "--api-key",
        envvar="COMFY_API_KEY",
        help="X-API-Key (or set COMFY_API_KEY).",
    ),
    base_url: Optional[str] = typer.Option(
        None,
        "--base-url",
        envvar="COMFY_CLOUD_BASE_URL",
        help="API base URL (default https://cloud.comfy.org).",
    ),
    timeout: float = typer.Option(120.0, "--timeout", help="HTTP timeout seconds."),
    max_retries: int = typer.Option(4, "--max-retries", help="Retries on 429/5xx (in addition to first try)."),
    raw: bool = typer.Option(False, "--raw", help="Print raw response body instead of JSON envelope."),
    verbose: bool = typer.Option(False, "--verbose", help="Include debug fields in JSON envelope."),
) -> None:
    """Root options apply to all subcommands."""
    settings = Settings.from_cli(
        base_url=base_url,
        api_key=api_key,
        timeout=timeout,
        max_retries=max_retries,
    )
    client = ComfyCloudClient(settings)
    ctx.obj = AppState(client=client, raw=raw, verbose=verbose)

    def _close() -> None:
        client.close()

    ctx.call_on_close(_close)


app.add_typer(workflow.app, name="workflow")
app.add_typer(job.app, name="job")
app.add_typer(asset.app, name="asset")
app.add_typer(file.app, name="file")
app.add_typer(model.app, name="model")
app.add_typer(node.app, name="node")
app.add_typer(user.app, name="user")
app.add_typer(system.app, name="system")


def main() -> None:
    """Console script entrypoint."""
    # Load `.env` from cwd or parents before Typer reads COMFY_* env vars.
    load_dotenv()
    app()
