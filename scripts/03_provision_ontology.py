"""Provision NPLO ontology in Fabric from OWL + mapping CSVs."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ontology_bench.owl_parser.parser import parse_owl
from ontology_bench.owl_parser.fabric_bridge import build_fabric_ontology
from ontology_bench.fabric_client.config import FabricConfig
from ontology_bench.fabric_client.ontology_api import OntologyClient


ONTOLOGY_NAME = "NPLO_Benchmark"
ONTOLOGY_DESC = "Non-Performing Loan Ontology - programmatically provisioned from OWL"


def main():
    cfg = FabricConfig.from_env()
    repo_root = Path(__file__).resolve().parent.parent
    ontology2data = repo_root.parent / "ontology2data"

    owl_path = ontology2data / "mapping" / "npl-ontology" / "ontology.xml"
    mappings_dir = ontology2data / "mapping"
    ddl_path = ontology2data / "schema" / "ddl.sql"

    # Validate paths
    for p, label in [(owl_path, "OWL"), (mappings_dir, "Mappings"), (ddl_path, "DDL")]:
        if not p.exists():
            print("ERROR: " + label + " not found at " + str(p))
            sys.exit(1)

    print("=== Phase 4: Provision NPLO Ontology ===")
    print("Workspace: " + cfg.workspace_id)
    print("Lakehouse: " + cfg.lakehouse_id)
    print()

    # Step 1: Parse OWL
    print("Step 1: Parsing OWL ontology...")
    parsed = parse_owl(owl_path)
    print("  " + str(len(parsed.classes)) + " classes, "
          + str(len(parsed.object_properties)) + " object properties, "
          + str(len(parsed.datatype_properties)) + " datatype properties")
    print()

    # Step 2: Build Fabric definition
    print("Step 2: Building Fabric ontology definition...")
    encoded_def, metadata = build_fabric_ontology(
        parsed=parsed,
        mappings_dir=mappings_dir,
        ddl_path=ddl_path,
        workspace_id=cfg.workspace_id,
        lakehouse_id=cfg.lakehouse_id,
        db_schema="dbo",
    )
    print()

    # Step 3: Create ontology in Fabric
    print("Step 3: Creating ontology in Fabric...")
    client = OntologyClient(cfg)

    # Check if ontology already exists
    existing = client.list_ontologies()
    for o in existing:
        if o.get("displayName") == ONTOLOGY_NAME:
            print("  Ontology '" + ONTOLOGY_NAME + "' already exists (id: " + o["id"] + ")")
            print("  Deleting and recreating...")
            client.delete_ontology(o["id"])
            print("  Deleted.")

    ontology_id = client.create_ontology(ONTOLOGY_NAME, ONTOLOGY_DESC)
    print("  Created ontology: " + ontology_id)
    print()

    # Step 4: Push definition
    print("Step 4: Pushing definition (entities + relationships + bindings)...")
    client.update_definition(ontology_id, encoded_def)
    print("  Definition pushed successfully!")
    print()

    # Save metadata
    meta_path = repo_root / "outputs" / "ontology_metadata.json"
    meta_path.parent.mkdir(parents=True, exist_ok=True)

    save_meta = {
        "ontology_id": ontology_id,
        "ontology_name": ONTOLOGY_NAME,
        "entity_count": len(metadata["entity_map"]),
        "relationship_count": len(metadata["relationship_map"]),
        "table_to_class": metadata["table_to_class"],
        "entities": {
            t: {"id": e["id"], "class_name": e["class_name"]}
            for t, e in metadata["entity_map"].items()
        },
        "relationships": {
            name: {"id": r["id"], "source": r["source_table"], "target": r["target_table"]}
            for name, r in metadata["relationship_map"].items()
        },
    }
    meta_path.write_text(json.dumps(save_meta, indent=2), encoding="utf-8")
    print("Metadata saved to: " + str(meta_path))

    print()
    print("=== Done! ===")
    print("Ontology '" + ONTOLOGY_NAME + "' is now in Fabric.")
    print()
    print("NEXT STEPS:")
    print("  1. Open Fabric UI -> navigate to the ontology")
    print("  2. Open the auto-provisioned graph model")
    print("  3. Click 'Refresh now' in the Schedule panel")
    print("  4. Wait for refresh to complete")
    print("  5. Explore the NPLO graph!")


if __name__ == "__main__":
    main()
