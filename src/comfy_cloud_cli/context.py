from __future__ import annotations

from typing import TYPE_CHECKING

import typer

if TYPE_CHECKING:
    from comfy_cloud_cli.state import AppState


def get_app_state(ctx: typer.Context) -> AppState:
    cur: typer.Context | None = ctx
    while cur is not None:
        obj = getattr(cur, "obj", None)
        if obj is not None:
            from comfy_cloud_cli.state import AppState as AppStateType

            if isinstance(obj, AppStateType):
                return obj
        cur = cur.parent
    raise typer.Exit(2)
