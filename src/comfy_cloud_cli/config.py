import os
from typing import Optional

from pydantic import BaseModel, Field


class Settings(BaseModel):
    """Resolved CLI settings (API key may be absent for optional-auth routes)."""

    base_url: str = Field(default="https://cloud.comfy.org")
    api_key: Optional[str] = None
    timeout: float = Field(default=120.0, ge=1.0)
    max_retries: int = Field(default=4, ge=0, le=10)

    @classmethod
    def from_cli(
        cls,
        *,
        base_url: Optional[str],
        api_key: Optional[str],
        timeout: float,
        max_retries: int,
    ) -> "Settings":
        key = api_key or os.environ.get("COMFY_API_KEY")
        url = (base_url or os.environ.get("COMFY_CLOUD_BASE_URL") or "https://cloud.comfy.org").rstrip(
            "/"
        )
        return cls(base_url=url, api_key=key, timeout=timeout, max_retries=max_retries)
