"""Fabric Graph Model REST API client."""

from __future__ import annotations

import time

import requests

from .auth import get_headers
from .config import FabricConfig

LRO_TIMEOUT = 300
LRO_DEFAULT_INTERVAL = 5


class GraphClient:
    """Query and manage Fabric Graph Models."""

    def __init__(self, cfg: FabricConfig):
        self._cfg = cfg
        self._base_url = f"{cfg.workspaces_url}/graphModels"

    def list_graph_models(self) -> list[dict]:
        items = []
        url = self._base_url
        while url:
            resp = requests.get(url, headers=get_headers(self._cfg))
            resp.raise_for_status()
            data = resp.json()
            items.extend(data.get("value", []))
            url = data.get("continuationUri")
        return items

    def get_graph_model(self, graph_id: str) -> dict:
        resp = requests.get(f"{self._base_url}/{graph_id}", headers=get_headers(self._cfg))
        resp.raise_for_status()
        return resp.json()

    def delete_graph_model(self, graph_id: str) -> None:
        resp = requests.delete(f"{self._base_url}/{graph_id}", headers=get_headers(self._cfg))
        resp.raise_for_status()

    def execute_query(self, graph_id: str, query: str) -> dict:
        """Execute a GQL query against a graph model."""
        url = f"{self._base_url}/{graph_id}/executeQuery?beta=true"
        resp = requests.post(url, headers=get_headers(self._cfg), json={"query": query})
        resp.raise_for_status()
        return resp.json()

    def get_definition(self, graph_id: str) -> dict:
        url = f"{self._base_url}/{graph_id}/getDefinition"
        resp = requests.post(url, headers=get_headers(self._cfg))
        if resp.status_code == 202:
            return self._poll_lro(resp)
        resp.raise_for_status()
        return resp.json()

    def refresh(self, graph_id: str, wait: bool = True, poll_interval: int = 10) -> dict:
        """Trigger a graph refresh. Note: this may return InvalidJobType (known Fabric limitation)."""
        url = f"{self._base_url}/{graph_id}/jobs/refreshGraph/instances"
        resp = requests.post(url, headers=get_headers(self._cfg))

        if resp.status_code == 200:
            return resp.json() if resp.content else {"status": "completed"}

        if resp.status_code == 202 and wait:
            return self._poll_lro(resp)

        resp.raise_for_status()
        return resp.json() if resp.content else {}

    def _poll_lro(self, initial_resp: requests.Response) -> dict:
        location = initial_resp.headers.get("Location", "")
        retry_after = int(initial_resp.headers.get("Retry-After", LRO_DEFAULT_INTERVAL))

        if not location:
            raise RuntimeError("LRO response missing Location header")

        start = time.time()
        while True:
            if time.time() - start > LRO_TIMEOUT:
                raise TimeoutError("LRO did not complete within timeout")

            time.sleep(retry_after)
            resp = requests.get(location, headers=get_headers(self._cfg))
            resp.raise_for_status()
            data = resp.json()
            status = data.get("status", "")

            if status in ("Succeeded", "Completed"):
                result_url = f"{location}/result"
                result_resp = requests.get(result_url, headers=get_headers(self._cfg))
                if result_resp.status_code == 200:
                    return result_resp.json()
                return data

            if status in ("Failed", "Cancelled"):
                error = data.get("error", {})
                raise RuntimeError(
                    f"LRO {status}: {error.get('errorCode', '?')} - {error.get('message', '?')}"
                )
