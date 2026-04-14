from __future__ import annotations

import json
import sys
from typing import Any, Mapping, Optional, Union

import httpx
import typer

from comfy_cloud_cli.context import get_app_state
from comfy_cloud_cli.errors import EXIT_HTTP_ERROR, EXIT_NETWORK
from comfy_cloud_cli.output import (
    binary_payload_info,
    emit_json,
    emit_raw_bytes,
    emit_raw_text,
    maybe_parse_json_error,
    wrap_response,
)
def _response_data(resp: httpx.Response, *, method: str) -> Any:
    ct = (resp.headers.get("content-type") or "").lower()
    if not resp.content:
        return None
    if "application/json" in ct:
        try:
            return resp.json()
        except json.JSONDecodeError:
            return maybe_parse_json_error(resp.content)
    if ct.startswith("text/"):
        return resp.text
    if method.upper() == "HEAD":
        return None
    return binary_payload_info(resp.content, resp.headers.get("content-type"))


def run_http(
    ctx: typer.Context,
    method: str,
    path: str,
    *,
    params: Optional[Union[Mapping[str, Any], list[tuple[str, Any]]]] = None,
    json_body: Any = None,
    content: Optional[bytes] = None,
    files: Optional[dict[str, Any]] = None,
    data: Optional[dict[str, Any]] = None,
    headers: Optional[dict[str, str]] = None,
) -> None:
    state = get_app_state(ctx)
    try:
        resp = state.client.request(
            method,
            path,
            params=params,
            json=json_body,
            content=content,
            files=files,
            data=data,
            headers=headers,
        )
    except httpx.RequestError as exc:
        if state.raw:
            sys.stderr.write(f"{type(exc).__name__}: {exc}\n")
            raise typer.Exit(EXIT_NETWORK) from exc
        emit_json(
            wrap_response(
                ok=False,
                status_code=0,
                headers=httpx.Headers(),
                error={"type": type(exc).__name__, "message": str(exc)},
            )
        )
        raise typer.Exit(EXIT_NETWORK) from exc

    if state.raw:
        if resp.status_code >= 400:
            sys.stderr.buffer.write(resp.content)
            raise typer.Exit(EXIT_HTTP_ERROR)
        emit_raw_bytes(resp.content)
        return

    ok = resp.status_code < 400
    data = _response_data(resp, method=method)
    err: Any = None
    if not ok and resp.content:
        err = _response_data(resp, method=method)
    envelope = wrap_response(ok=ok, status_code=resp.status_code, headers=resp.headers, data=data, error=err)
    if state.verbose:
        envelope["verbose"] = {"request_path": path, "request_method": method.upper()}
    emit_json(envelope)
    if not ok:
        raise typer.Exit(EXIT_HTTP_ERROR)


def run_http_text_ok(
    ctx: typer.Context,
    method: str,
    path: str,
    *,
    params: Optional[Union[Mapping[str, Any], list[tuple[str, Any]]]] = None,
    json_body: Any = None,
    content: Optional[bytes] = None,
    files: Optional[dict[str, Any]] = None,
    data: Optional[dict[str, Any]] = None,
    headers: Optional[dict[str, str]] = None,
) -> None:
    """Like run_http but treats text/plain errors as JSON envelope error body."""

    state = get_app_state(ctx)
    try:
        resp = state.client.request(
            method,
            path,
            params=params,
            json=json_body,
            content=content,
            files=files,
            data=data,
            headers=headers,
        )
    except httpx.RequestError as exc:
        if state.raw:
            sys.stderr.write(f"{type(exc).__name__}: {exc}\n")
            raise typer.Exit(EXIT_NETWORK) from exc
        emit_json(
            wrap_response(
                ok=False,
                status_code=0,
                headers=httpx.Headers(),
                error={"type": type(exc).__name__, "message": str(exc)},
            )
        )
        raise typer.Exit(EXIT_NETWORK) from exc

    if state.raw:
        if resp.status_code >= 400:
            emit_raw_text(resp.text)
            raise typer.Exit(EXIT_HTTP_ERROR)
        emit_raw_bytes(resp.content)
        return

    ok = resp.status_code < 400
    ct = (resp.headers.get("content-type") or "").lower()
    if ok:
        if "application/json" in ct and resp.content:
            try:
                data: Any = resp.json()
            except json.JSONDecodeError:
                data = maybe_parse_json_error(resp.content)
        elif resp.content and not ct.startswith("text/"):
            data = binary_payload_info(resp.content, resp.headers.get("content-type"))
        elif resp.content:
            data = resp.text
        else:
            data = None
        err = None
    else:
        data = None
        if resp.content:
            if "application/json" in ct:
                try:
                    err = resp.json()
                except json.JSONDecodeError:
                    err = maybe_parse_json_error(resp.content)
            else:
                err = resp.text
        else:
            err = None

    envelope = wrap_response(ok=ok, status_code=resp.status_code, headers=resp.headers, data=data, error=err)
    if state.verbose:
        envelope["verbose"] = {"request_path": path, "request_method": method.upper()}
    emit_json(envelope)
    if not ok:
        raise typer.Exit(EXIT_HTTP_ERROR)


def run_head(ctx: typer.Context, path: str) -> None:
    state = get_app_state(ctx)
    try:
        resp = state.client.request("HEAD", path)
    except httpx.RequestError as exc:
        emit_json(
            wrap_response(
                ok=False,
                status_code=0,
                headers=httpx.Headers(),
                error={"type": type(exc).__name__, "message": str(exc)},
            )
        )
        raise typer.Exit(EXIT_NETWORK) from exc

    if state.raw:
        sys.stdout.write(str(resp.status_code))
        sys.stdout.write("\n")
        if not ok_head(resp.status_code):
            raise typer.Exit(EXIT_HTTP_ERROR)
        return

    ok = ok_head(resp.status_code)
    envelope = wrap_response(
        ok=ok,
        status_code=resp.status_code,
        headers=resp.headers,
        data=None,
        error=None if ok else {"message": "not found or error", "status_code": resp.status_code},
    )
    if state.verbose:
        envelope["verbose"] = {"request_path": path, "request_method": "HEAD"}
    emit_json(envelope)
    if not ok:
        raise typer.Exit(EXIT_HTTP_ERROR)


def ok_head(code: int) -> bool:
    return 200 <= code < 300
