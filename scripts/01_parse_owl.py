"""Parse the NPLO OWL ontology and output summary + JSON."""

import sys
from pathlib import Path

# Allow running from repo root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ontology_bench.owl_parser.parser import parse_owl


def main() -> None:
    # Default path to the OWL file (sister repo)
    default_owl = Path(__file__).resolve().parent.parent.parent / "ontology2data" / "mapping" / "npl-ontology" / "ontology.xml"
    owl_path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_owl

    if not owl_path.exists():
        print(f"ERROR: OWL file not found at {owl_path}")
        sys.exit(1)

    print(f"Parsing: {owl_path}")
    print()

    ontology = parse_owl(owl_path)

    # Print summary
    print(ontology.summary)
    print()

    # Write JSON
    out_path = Path(__file__).resolve().parent.parent / "outputs" / "parsed_ontology.json"
    ontology.to_json(out_path)
    print(f"Written to: {out_path}")


if __name__ == "__main__":
    main()
