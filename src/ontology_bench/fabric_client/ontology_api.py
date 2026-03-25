"""Fabric Ontology REST API client."""

from __future__ import annotations

import time

import requests

from .auth import get_headers
from .config import FabricConfig

LRO_TIMEOUT = 300  # 5 minutes
LRO_DEFAULT_INTERVAL = 5


class OntologyClient:
    """CRUD operations against the Fabric Ontology API."""

    def __init__(self, cfg: FabricConfig):
        self._cfg = cfg
        self._base_url = f"{cfg.workspaces_url}/ontologies"

    # -- CRUD --

    def list_ontologies(self) -> list[dict]:
        items = []
        url = self._base_url
        while url:
            resp = requests.get(url, headers=get_headers(self._cfg))
            resp.raise_for_status()
            data = resp.json()
            items.extend(data.get("value", []))
            url = data.get("continuationUri")
        return items

    def create_ontology(
        self, display_name: str, description: str = "", definition: dict | None = None
    ) -> str:
        """Create an ontology and return its ID."""
        body: dict = {"displayName": display_name, "description": description}
        if definition:
            body["definition"] = definition

        resp = requests.post(self._base_url, headers=get_headers(self._cfg), json=body)

        if resp.status_code == 202:
            result = self._poll_lro(resp)
            ont_id = result.get("id", "")
            if ont_id:
                return ont_id
            # Fallback: find by name
            return self._find_by_name(display_name)

        if resp.status_code in (400, 409):
            # May be retryable (name not available yet after delete, or conflict)
            try:
                error = resp.json()
            except Exception:
                error = {}
            if error.get("isRetriable") or "NotAvailableYet" in error.get("errorCode", ""):
                print("    Retryable error: " + error.get("message", ""))
                print("    Waiting 30s and retrying...")
                time.sleep(30)
                return self.create_ontology(display_name, description, definition)
            if "AlreadyInUse" in error.get("errorCode", ""):
                # Name exists but not in list — find it
                found = self._find_by_name(display_name)
                if found:
                    return found

        resp.raise_for_status()
        return resp.json().get("id", "")

    def _find_by_name(self, display_name: str) -> str:
        """Find an ontology by display name."""
        import time
        time.sleep(3)
        for o in self.list_ontologies():
            if o.get("displayName") == display_name:
                return o["id"]
        return ""

    def get_ontology(self, ontology_id: str) -> dict:
        resp = requests.get(f"{self._base_url}/{ontology_id}", headers=get_headers(self._cfg))
        resp.raise_for_status()
        return resp.json()

    def delete_ontology(self, ontology_id: str) -> None:
        resp = requests.delete(f"{self._base_url}/{ontology_id}", headers=get_headers(self._cfg))
        resp.raise_for_status()

    # -- Definition --

    def get_definition(self, ontology_id: str) -> dict:
        """Get raw definition (base64 parts)."""
        url = f"{self._base_url}/{ontology_id}/getDefinition"
        resp = requests.post(url, headers=get_headers(self._cfg))

        if resp.status_code == 202:
            return self._poll_lro(resp)
        resp.raise_for_status()
        return resp.json()

    def update_definition(self, ontology_id: str, definition: dict) -> dict:
        """Push a full definition update."""
        url = f"{self._base_url}/{ontology_id}/updateDefinition"
        resp = requests.post(url, headers=get_headers(self._cfg), json={"definition": definition})

        if resp.status_code == 202:
            return self._poll_lro(resp)
        resp.raise_for_status()
        return resp.json() if resp.content else {}

    # -- LRO polling --

    def _poll_lro(self, initial_resp: requests.Response) -> dict:
        """Poll a long-running operation until completion."""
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

            if status == "Succeeded":
                # Fetch the result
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
