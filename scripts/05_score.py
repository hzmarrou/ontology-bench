"""Score benchmark responses and produce comparison scorecard."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ontology_bench.scoring.scenario_loader import load_golden_answers
from ontology_bench.scoring.evaluator import (
    AgentResponse,
    ScoreResult,
    generate_scorecard,
    score_all,
)


def main():
    repo_root = Path(__file__).resolve().parent.parent
    responses_path = repo_root / "outputs" / "responses.json"

    if not responses_path.exists():
        print("ERROR: responses.json not found. Run 04_run_benchmark.py first.")
        sys.exit(1)

    # Load responses
    raw = json.loads(responses_path.read_text(encoding="utf-8"))
    responses = [AgentResponse(**r) for r in raw]

    naked_responses = [r for r in responses if r.agent_type == "naked"]
    onto_responses = [r for r in responses if r.agent_type == "ontology"]

    print("=== Benchmark Scorer ===")
    print("Naked responses:    " + str(len(naked_responses)))
    print("Ontology responses: " + str(len(onto_responses)))
    print()

    # Load golden answers
    golden = load_golden_answers()

    # Score
    naked_results = score_all(naked_responses, golden)
    onto_results = score_all(onto_responses, golden)

    # Summary stats
    naked_total = sum(r.total_score for r in naked_results)
    naked_max = sum(r.max_score for r in naked_results)
    onto_total = sum(r.total_score for r in onto_results)
    onto_max = sum(r.max_score for r in onto_results)

    print("--- Results ---")
    print()
    print("Naked Agent:    " + str(naked_total) + "/" + str(naked_max)
          + " (" + str(round(naked_total / naked_max * 100)) + "%)")
    print("Ontology Agent: " + str(onto_total) + "/" + str(onto_max)
          + " (" + str(round(onto_total / onto_max * 100)) + "%)")
    print()

    # Breakdown by domain
    nplo_naked = [r for r in naked_results if r.scenario_id.startswith("NPLO_")]
    nplo_onto = [r for r in onto_results if r.scenario_id.startswith("NPLO_")]
    graph_naked = [r for r in naked_results if r.scenario_id.startswith("GRAPH_")]
    graph_onto = [r for r in onto_results if r.scenario_id.startswith("GRAPH_")]

    def _sum(results):
        t = sum(r.total_score for r in results)
        m = sum(r.max_score for r in results)
        return str(t) + "/" + str(m) + " (" + str(round(t / m * 100) if m else 0) + "%)"

    print("By domain:")
    print("  NPLO Metrics (30):  Naked=" + _sum(nplo_naked) + "  Ontology=" + _sum(nplo_onto))
    print("  Graph Traversal (10): Naked=" + _sum(graph_naked) + "  Ontology=" + _sum(graph_onto))
    print()

    # Breakdown by scoring dimension
    def _dimension(results, attr):
        correct = sum(1 for r in results if getattr(r, attr))
        total = len(results)
        return str(correct) + "/" + str(total)

    print("By dimension:")
    print("                        Naked          Ontology")
    print("  Metric correct:       " + _dimension(nplo_naked, "metric_correct").ljust(15)
          + _dimension(nplo_onto, "metric_correct"))
    print("  Tables correct:       " + _dimension(naked_results, "tables_correct").ljust(15)
          + _dimension(onto_results, "tables_correct"))
    print("  Guardrail respected:  " + _dimension(naked_results, "guardrail_respected").ljust(15)
          + _dimension(onto_results, "guardrail_respected"))
    print("  Ambiguity detected:   " + _dimension(naked_results, "ambiguity_detected").ljust(15)
          + _dimension(onto_results, "ambiguity_detected"))
    print()

    # Winners per scenario
    naked_by_id = {r.scenario_id: r for r in naked_results}
    onto_by_id = {r.scenario_id: r for r in onto_results}

    naked_wins = 0
    onto_wins = 0
    ties = 0
    for sid in sorted(naked_by_id.keys()):
        n = naked_by_id[sid]
        o = onto_by_id.get(sid)
        if o:
            if n.total_score > o.total_score:
                naked_wins += 1
            elif o.total_score > n.total_score:
                onto_wins += 1
            else:
                ties += 1

    print("Wins:  Naked=" + str(naked_wins) + "  Ontology=" + str(onto_wins) + "  Tie=" + str(ties))
    print()

    # Generate scorecard
    scorecard_md = generate_scorecard(naked_results, onto_results)

    # Save outputs
    scorecard_md_path = repo_root / "outputs" / "scorecard.md"
    scorecard_md_path.write_text(scorecard_md, encoding="utf-8")
    print("Scorecard: " + str(scorecard_md_path))

    # Save JSON results
    scorecard_json = {
        "summary": {
            "naked_score": naked_total,
            "naked_max": naked_max,
            "naked_pct": round(naked_total / naked_max * 100),
            "ontology_score": onto_total,
            "ontology_max": onto_max,
            "ontology_pct": round(onto_total / onto_max * 100),
            "naked_wins": naked_wins,
            "ontology_wins": onto_wins,
            "ties": ties,
        },
        "by_domain": {
            "nplo_metric": {
                "naked": _sum(nplo_naked),
                "ontology": _sum(nplo_onto),
            },
            "graph_traversal": {
                "naked": _sum(graph_naked),
                "ontology": _sum(graph_onto),
            },
        },
        "details": [
            {
                "scenario_id": r.scenario_id,
                "agent_type": r.agent_type,
                "total_score": r.total_score,
                "max_score": r.max_score,
                "metric_correct": r.metric_correct,
                "tables_correct": r.tables_correct,
                "ambiguity_detected": r.ambiguity_detected,
                "guardrail_respected": r.guardrail_respected,
                "notes": r.notes,
            }
            for r in naked_results + onto_results
        ],
    }
    scorecard_json_path = repo_root / "outputs" / "scorecard.json"
    scorecard_json_path.write_text(json.dumps(scorecard_json, indent=2), encoding="utf-8")
    print("JSON: " + str(scorecard_json_path))


if __name__ == "__main__":
    main()
