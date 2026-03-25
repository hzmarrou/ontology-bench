"""Azure token acquisition for Fabric API access."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time

import requests

from .config import FabricConfig

FABRIC_SCOPE = "https://api.fabric.microsoft.com/.default"

# Simple in-memory token cache
_token_cache: dict[str, tuple[str, float]] = {}


def get_token(cfg: FabricConfig) -> str:
    """Get a valid access token, using cache if not expired."""
    cache_key = f"{cfg.tenant_id}:{cfg.client_id}:{cfg.auth_mode}"

    if cache_key in _token_cache:
        token, expires_at = _token_cache[cache_key]
        if time.time() < expires_at - 60:  # 60s safety margin
            return token

    if cfg.auth_mode == "azcli":
        token, expires_at = _get_token_azcli()
    else:
        token, expires_at = _get_token_spn(cfg)

    _token_cache[cache_key] = (token, expires_at)
    return token


def get_headers(cfg: FabricConfig) -> dict[str, str]:
    """Return Authorization + Content-Type headers."""
    return {
        "Authorization": f"Bearer {get_token(cfg)}",
        "Content-Type": "application/json",
    }


def _get_token_spn(cfg: FabricConfig) -> tuple[str, float]:
    """Get token via service principal (client credentials)."""
    url = f"https://login.microsoftonline.com/{cfg.tenant_id}/oauth2/v2.0/token"
    resp = requests.post(url, data={
        "grant_type": "client_credentials",
        "client_id": cfg.client_id,
        "client_secret": cfg.client_secret,
        "scope": FABRIC_SCOPE,
    })
    resp.raise_for_status()
    data = resp.json()
    token = data["access_token"]
    expires_in = data.get("expires_in", 3600)
    return token, time.time() + int(expires_in)


def _find_az() -> str:
    """Find the az CLI executable, handling Windows paths."""
    az = shutil.which("az")
    if az:
        return az
    # Common Windows install locations
    for candidate in [
        r"C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd",
        r"C:\Program Files (x86)\Microsoft SDKs\Azure\CLI2\wbin\az.cmd",
    ]:
        if shutil.which(candidate) or __import__("os").path.exists(candidate):
            return candidate
    return "az"  # fallback, let subprocess find it


def _get_token_azcli() -> tuple[str, float]:
    """Get token via Azure CLI (az account get-access-token)."""
    az = _find_az()
    result = subprocess.run(
        [az, "account", "get-access-token", "--resource", "https://api.fabric.microsoft.com"],
        capture_output=True,
        text=True,
        shell=sys.platform == "win32",
    )
    if result.returncode != 0:
        raise RuntimeError(f"az cli failed: {result.stderr}")

    data = json.loads(result.stdout)
    token = data["accessToken"]
    # Azure CLI returns expiresOn as a datetime string; use a safe default
    return token, time.time() + 3000
