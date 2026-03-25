"""Load NPLO CSV data from ontology2data into Fabric Lakehouse."""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ontology_bench.fabric_client.config import FabricConfig
from ontology_bench.fabric_client.data_loader import (
    NPLO_TABLES,
    load_all_nplo,
    save_manifest,
)
from ontology_bench.fabric_client.livy_api import LivyClient


def main() -> None:
    cfg = FabricConfig.from_env()

    # Resolve paths to sister repo
    repo_root = Path(__file__).resolve().parent.parent
    ontology2data = repo_root.parent / "ontology2data"

    data_dir = ontology2data / "data"
    ddl_path = ontology2data / "schema" / "ddl.sql"

    if not data_dir.exists():
        print(f"ERROR: data directory not found at {data_dir}")
        sys.exit(1)
    if not ddl_path.exists():
        print(f"ERROR: DDL file not found at {ddl_path}")
        sys.exit(1)

    print(f"Data dir:  {data_dir}")
    print(f"DDL file:  {ddl_path}")
    print(f"Workspace: {cfg.workspace_id}")
    print(f"Lakehouse: {cfg.lakehouse_id}")
    print(f"Tables:    {len(NPLO_TABLES)} NPLO tables")
    print()

    print("Opening Livy session...")
    start = time.time()

    with LivyClient(cfg) as livy:
        session_time = time.time() - start
        print(f"Session ready ({session_time:.1f}s)")
        print()

        print("Loading tables...")
        results = load_all_nplo(livy, data_dir, ddl_path)

        print()
        print(f"Done. {len(results)} tables, {sum(results.values()):,} total rows")

    total_time = time.time() - start
    print(f"Total time: {total_time:.1f}s")

    # Save manifest
    manifest_path = repo_root / "outputs" / "load_manifest.json"
    save_manifest(results, manifest_path)
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
