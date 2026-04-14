from __future__ import annotations

import time
from typing import Any, Mapping, Optional, Union

import httpx

from comfy_cloud_cli.config import Settings


class ComfyCloudClient:
    def __init__(self, settings: Settings) -> None:
        headers: dict[str, str] = {"accept": "application/json,*/*"}
        if settings.api_key:
            headers["X-API-Key"] = settings.api_key
        self._settings = settings
        self._client = httpx.Client(
            base_url=settings.base_url,
            headers=headers,
            timeout=httpx.Timeout(settings.timeout),
            follow_redirects=False,
            trust_env=False,
        )

    def close(self) -> None:
        self._client.close()

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Union[Mapping[str, Any], list[tuple[str, Any]]]] = None,
        json: Any = None,
        content: Optional[bytes] = None,
        files: Optional[dict[str, Any]] = None,
        data: Optional[Union[dict[str, Any], list[tuple[str, Any]]]] = None,
        headers: Optional[dict[str, str]] = None,
    ) -> httpx.Response:
        last_exc: Optional[BaseException] = None
        attempts = self._settings.max_retries + 1
        for attempt in range(attempts):
            try:
                resp = self._client.request(
                    method,
                    path,
                    params=params,
                    json=json,
                    content=content,
                    files=files,
                    data=data,
                    headers=headers,
                )
            except httpx.RequestError as exc:
                last_exc = exc
                if attempt >= attempts - 1:
                    raise
                self._sleep_backoff(attempt)
                continue

            if resp.status_code in (429, 500, 502, 503) and attempt < attempts - 1:
                self._sleep_backoff(attempt)
                continue
            return resp

        assert last_exc is not None
        raise last_exc

    @staticmethod
    def _sleep_backoff(attempt: int) -> None:
        delay = min(30.0, 0.5 * (2**attempt))
        time.sleep(delay)
