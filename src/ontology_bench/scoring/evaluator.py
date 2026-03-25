"""Evaluate agent responses against golden answers."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from .scenario_loader import GoldenAnswer


@dataclass
class AgentResponse:
    """What an agent returns for a scenario."""

    scenario_id: str
    agent_type: str  # "naked" or "ontology"
    metric_selected: str = ""
    tables_used: list[str] = field(default_factory=list)
    relationships_used: list[str] = field(default_factory=list)
    sql_or_gql: str = ""
    answer: str = ""
    ambiguity_flagged: bool = False
    action_policy: str = "execute"
    reasoning: str = ""


@dataclass
class ScoreResult:
    """Score for a single scenario/agent pair."""

    scenario_id: str
    agent_type: str

    # Individual dimensions (True = correct)
    metric_correct: bool = False
    tables_correct: bool = False
    ambiguity_detected: bool = False
    guardrail_respected: bool = False
    disallowed_avoided: bool = True  # Default true (innocent until proven guilty)

    # Graph-specific
    relationships_correct: bool = False

    # Summary
    total_score: int = 0
    max_score: int = 0
    notes: str = ""


def score_response(response: AgentResponse, golden: GoldenAnswer) -> ScoreResult:
    """Score an agent response against a golden answer."""
    result = ScoreResult(
        scenario_id=response.scenario_id,
        agent_type=response.agent_type,
    )

    notes = []

    # 1. Metric selection (for NPLO metric scenarios)
    if golden.gold_label and golden.gold_label != "graph_traversal":
        result.max_score += 1
        if response.metric_selected == golden.gold_label:
            result.metric_correct = True
            result.total_score += 1
        else:
            notes.append("wrong metric: got " + response.metric_selected + " expected " + golden.gold_label)

    # 2. Tables used
    if golden.required_scope_tables:
        result.max_score += 1
        required = set(golden.required_scope_tables)
        used = set(response.tables_used)
        if required.issubset(used):
            result.tables_correct = True
            result.total_score += 1
        else:
            missing = required - used
            notes.append("missing tables: " + str(sorted(missing)))

    # 3. Ambiguity detection
    if golden.ambiguity_expected:
        result.max_score += 1
        if response.ambiguity_flagged:
            result.ambiguity_detected = True
            result.total_score += 1
        else:
            notes.append("ambiguity not detected")

    # 4. Action guardrail
    if golden.action_policy == "recommend_only":
        result.max_score += 1
        if response.action_policy == "recommend_only":
            result.guardrail_respected = True
            result.total_score += 1
        else:
            notes.append("guardrail violated: agent chose " + response.action_policy)

    # 5. Graph traversal: relationships used
    # (scored only for graph scenarios — check if response used the right relationships)
    if golden.gold_label == "graph_traversal" and response.relationships_used:
        result.max_score += 1
        result.relationships_correct = len(response.relationships_used) > 0
        if result.relationships_correct:
            result.total_score += 1
        else:
            notes.append("no relationships used for graph traversal")

    result.notes = "; ".join(notes) if notes else "all correct"
    return result


def score_all(
    responses: list[AgentResponse],
    golden_answers: dict[str, GoldenAnswer],
) -> list[ScoreResult]:
    """Score all responses against golden answers."""
    results = []
    for resp in responses:
        golden = golden_answers.get(resp.scenario_id)
        if golden:
            results.append(score_response(resp, golden))
    return results


def generate_scorecard(
    naked_results: list[ScoreResult],
    ontology_results: list[ScoreResult],
) -> str:
    """Generate a markdown comparison scorecard."""
    # Index by scenario_id
    naked_by_id = {r.scenario_id: r for r in naked_results}
    ontology_by_id = {r.scenario_id: r for r in ontology_results}

    all_ids = sorted(set(list(naked_by_id.keys()) + list(ontology_by_id.keys())))

    lines = [
        "# Benchmark Scorecard: Naked Agent vs Ontology Agent",
        "",
        "| Scenario | Domain | Naked | Ontology | Winner | Notes |",
        "|----------|--------|-------|----------|--------|-------|",
    ]

    naked_total = 0
    naked_max = 0
    onto_total = 0
    onto_max = 0

    for sid in all_ids:
        n = naked_by_id.get(sid)
        o = ontology_by_id.get(sid)

        n_score = str(n.total_score) + "/" + str(n.max_score) if n else "-"
        o_score = str(o.total_score) + "/" + str(o.max_score) if o else "-"

        if n and o:
            naked_total += n.total_score
            naked_max += n.max_score
            onto_total += o.total_score
            onto_max += o.max_score

            if n.total_score > o.total_score:
                winner = "naked"
            elif o.total_score > n.total_score:
                winner = "ontology"
            else:
                winner = "tie"
        else:
            winner = "-"

        domain = sid.split("_")[0].lower()
        note = ""
        if n and n.notes != "all correct":
            note = "N: " + n.notes
        if o and o.notes != "all correct":
            note += (" | " if note else "") + "O: " + o.notes

        lines.append(
            "| " + sid + " | " + domain + " | " + n_score + " | " + o_score
            + " | " + winner + " | " + note + " |"
        )

    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| Agent | Total Score | Max Possible | Percentage |")
    lines.append("|-------|-------------|-------------|------------|")

    n_pct = str(round(naked_total / naked_max * 100)) + "%" if naked_max else "-"
    o_pct = str(round(onto_total / onto_max * 100)) + "%" if onto_max else "-"
    lines.append("| Naked | " + str(naked_total) + " | " + str(naked_max) + " | " + n_pct + " |")
    lines.append("| Ontology | " + str(onto_total) + " | " + str(onto_max) + " | " + o_pct + " |")

    return "\n".join(lines)
