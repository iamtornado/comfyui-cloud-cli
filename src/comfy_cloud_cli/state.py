from dataclasses import dataclass

from comfy_cloud_cli.client import ComfyCloudClient


@dataclass
class AppState:
    client: ComfyCloudClient
    raw: bool
    verbose: bool
