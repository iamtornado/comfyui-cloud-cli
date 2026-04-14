from __future__ import annotations

from typer.testing import CliRunner

from comfy_cloud_cli.main import app


def test_cli_help() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "workflow" in result.stdout


def test_subcommand_help_tree() -> None:
    runner = CliRunner()
    for group in ("workflow", "job", "asset", "file", "model", "node", "user", "system"):
        r = runner.invoke(app, [group, "--help"])
        assert r.exit_code == 0, r.stdout
