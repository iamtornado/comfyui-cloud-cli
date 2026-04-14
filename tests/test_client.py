from __future__ import annotations

import os

from comfy_cloud_cli.config import Settings


def test_settings_env_key(monkeypatch) -> None:
    monkeypatch.setenv("COMFY_API_KEY", "abc")
    s = Settings.from_cli(base_url=None, api_key=None, timeout=30.0, max_retries=0)
    assert s.api_key == "abc"


def test_settings_cli_key_overrides_env(monkeypatch) -> None:
    monkeypatch.setenv("COMFY_API_KEY", "env")
    s = Settings.from_cli(base_url=None, api_key="cli", timeout=30.0, max_retries=0)
    assert s.api_key == "cli"
