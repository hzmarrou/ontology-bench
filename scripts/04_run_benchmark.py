"""Run both agents on all 40 benchmark scenarios and save responses."""

import json
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ontology_bench.scoring.scenario_loader import load_all_scenarios
from ontology_bench.agents.naked_agent import NakedAgent
from ontology_bench.agents.ontology_agent import OntologyAgent


def main():
    scenarios = load_all_scenarios()
    print("=== Benchmark Runner ===")
    print("Scenarios: " + str(len(scenarios)))
    print()

    naked = NakedAgent()
    onto = OntologyAgent()

    all_responses = []

    # Run naked agent
    print("Running Naked Agent...")
    for s in scenarios:
        resp = naked.answer(s)
        all_responses.append(asdict(resp))
    print("  " + str(len(scenarios)) + " responses collected")

    # Run ontology agent
    print("Running Ontology Agent...")
    for s in scenarios:
        resp = onto.answer(s)
        all_responses.append(asdict(resp))
    print("  " + str(len(scenarios)) + " responses collected")

    # Save
    out_path = Path(__file__).resolve().parent.parent / "outputs" / "responses.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(all_responses, indent=2), encoding="utf-8")

    print()
    print("Total: " + str(len(all_responses)) + " responses saved to " + str(out_path))


if __name__ == "__main__":
    main()
