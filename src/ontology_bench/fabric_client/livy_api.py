"""Fabric Livy API client for Spark SQL execution."""

from __future__ import annotations

import time

import requests

from .auth import get_headers
from .config import FabricConfig

MAX_POLL_SECONDS = 600  # 10 minute timeout (Spark cold start can be slow)
SESSION_POLL_INTERVAL = 10
STATEMENT_POLL_INTERVAL = 3


class LivyClient:
    """Context-managed Spark session via Fabric Livy API."""

    def __init__(self, cfg: FabricConfig):
        self._cfg = cfg
        self._base_url = (
            f"{cfg.API_BASE}/workspaces/{cfg.workspace_id}"
            f"/lakehouses/{cfg.lakehouse_id}"
            f"/livyapi/versions/2023-12-01/sessions"
        )
        self._session_id: str | None = None
        self._session_url: str | None = None

    def __enter__(self) -> LivyClient:
        self._create_session()
        return self

    def __exit__(self, *exc):
        self._close_session()

    # -- Session lifecycle --

    def _create_session(self) -> None:
        headers = get_headers(self._cfg)
        # Request minimal Spark resources (fits F4 capacity: 8 cores / 56GB)
        session_config = {
            "kind": "spark",
            "driverMemory": "4g",
            "driverCores": 1,
            "executorMemory": "4g",
            "executorCores": 1,
            "numExecutors": 1,
        }
        resp = requests.post(self._base_url, headers=headers, json=session_config)
        if resp.status_code not in (200, 201, 202):
            raise RuntimeError(f"Failed to create Livy session: {resp.status_code} {resp.text}")

        data = resp.json()
        self._session_id = str(data["id"])

        # Fabric may return a Location header with the canonical session URL
        location = resp.headers.get("Location")
        if location:
            self._session_url = location
        else:
            self._session_url = f"{self._base_url}/{self._session_id}"

        self._wait_for_idle()

    def _wait_for_idle(self) -> None:
        start = time.time()
        last_state = ""
        while True:
            elapsed = time.time() - start
            if elapsed > MAX_POLL_SECONDS:
                raise TimeoutError("Livy session did not become idle within timeout")

            headers = get_headers(self._cfg)
            resp = requests.get(self._session_url, headers=headers)

            if resp.status_code == 404:
                # Session not yet provisioned — Spark cluster spinning up
                if "not_started" != last_state:
                    print(f"  Session state: not_started (waiting for Spark cluster) ({elapsed:.0f}s)")
                    last_state = "not_started"
                time.sleep(SESSION_POLL_INTERVAL)
                continue

            resp.raise_for_status()
            data = resp.json()
            state = data.get("state", "")

            if state != last_state:
                print(f"  Session state: {state} ({elapsed:.0f}s)")
                last_state = state

            if state == "idle":
                return
            if state in ("dead", "killed", "error", "shutting_down"):
                raise RuntimeError(f"Livy session entered bad state: {state}")

            time.sleep(SESSION_POLL_INTERVAL)

    def _close_session(self) -> None:
        if self._session_url:
            try:
                headers = get_headers(self._cfg)
                requests.delete(self._session_url, headers=headers)
            except Exception:
                pass  # Best-effort cleanup
            self._session_id = None
            self._session_url = None

    # -- Statement execution --

    def sql(self, statement: str) -> str | None:
        """Execute a Spark SQL statement and return the text output."""
        escaped = statement.replace("\\", "\\\\").replace('"', '\\"')
        code = f'spark.sql("{escaped}").show(1000, truncate=False)'
        return self.execute(code, kind="spark")

    def execute(self, code: str, kind: str = "spark") -> str | None:
        """Submit arbitrary code and return output text."""
        if not self._session_url:
            raise RuntimeError("No active Livy session")

        headers = get_headers(self._cfg)
        stmt_url = f"{self._session_url}/statements"
        resp = requests.post(stmt_url, headers=headers, json={"code": code, "kind": kind})

        if resp.status_code not in (200, 201):
            raise RuntimeError(f"Failed to submit statement: {resp.status_code} {resp.text}")

        stmt = resp.json()
        stmt_id = stmt["id"]
        poll_url = f"{stmt_url}/{stmt_id}"

        start = time.time()
        while stmt.get("state") not in ("available", "error", "cancelled"):
            if time.time() - start > MAX_POLL_SECONDS:
                raise TimeoutError("Statement did not complete within timeout")
            time.sleep(STATEMENT_POLL_INTERVAL)
            headers = get_headers(self._cfg)
            stmt = requests.get(poll_url, headers=headers).json()

        if stmt.get("state") == "error":
            output = stmt.get("output", {})
            raise RuntimeError(
                f"Statement error: {output.get('ename', '?')}: {output.get('evalue', '?')}"
            )

        if stmt.get("state") == "cancelled":
            raise RuntimeError("Statement was cancelled")

        output = stmt.get("output", {})
        data = output.get("data", {})
        return data.get("text/plain")

    def execute_sql_direct(self, statement: str) -> str | None:
        """Execute SQL using pyspark print to capture exact output."""
        escaped = statement.replace("\\", "\\\\").replace('"', '\\"')
        code = f'print(spark.sql("{escaped}").toPandas().to_string())'
        return self.execute(code, kind="pyspark")
