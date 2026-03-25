"""Fabric configuration loaded from environment."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class FabricConfig:
    """All Azure / Fabric settings needed by the client modules."""

    tenant_id: str
    client_id: str
    client_secret: str
    workspace_id: str
    lakehouse_id: str
    auth_mode: str = "azcli"  # "azcli" or "spn"

    API_BASE: str = "https://api.fabric.microsoft.com/v1"

    @property
    def workspaces_url(self) -> str:
        return f"{self.API_BASE}/workspaces/{self.workspace_id}"

    @classmethod
    def from_env(cls, env_path: Path | None = None) -> FabricConfig:
        """Load config from .env file or environment variables."""
        if env_path:
            load_dotenv(env_path)
        else:
            # Walk up from this file to find .env
            for parent in Path(__file__).resolve().parents:
                candidate = parent / ".env"
                if candidate.exists():
                    load_dotenv(candidate)
                    break

        return cls(
            tenant_id=os.environ.get("AZURE_TENANT_ID", ""),
            client_id=os.environ.get("AZURE_CLIENT_ID", ""),
            client_secret=os.environ.get("AZURE_CLIENT_SECRET", ""),
            workspace_id=os.environ.get("FABRIC_WORKSPACE_ID", ""),
            lakehouse_id=os.environ.get("FABRIC_LAKEHOUSE_ID", ""),
            auth_mode=os.environ.get("FABRIC_AUTH_MODE", "azcli"),
        )
