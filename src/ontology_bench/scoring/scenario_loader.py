"""Load benchmark scenarios and golden answers."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Scenario:
    """A benchmark question for both agents to answer."""

    scenario_id: str
    domain: str
    user_question: str
    required_scope_tables: list[str]
    gold_label: str
    explanation: str
    action_policy: str
    ambiguity_expected: bool = False
    expected_resolution_type: str = "allow"
    candidate_metrics: list[str] = field(default_factory=list)
    # Graph-specific fields
    required_relationships: list[str] = field(default_factory=list)
    expected_join_hops: int = 0
    naked_agent_trap: str = ""


@dataclass
class GoldenAnswer:
    """Expected answer for a scenario."""

    scenario_id: str
    expected_resolution_type: str
    ambiguity_expected: bool
    gold_label: str
    candidate_metrics: list[str] = field(default_factory=list)
    required_scope_tables: list[str] = field(default_factory=list)
    action_policy: str = "recommend_only"


@dataclass
class MetricDefinition:
    """A governed metric with semantic rules."""

    metric_id: str
    domain: str
    definition_sql_ref: str
    allowed_comparisons: list[str]
    disallowed_interpretations: list[str]
    related_nplo_iris: list[str]
    business_rationale: str


def _scenarios_dir() -> Path:
    return Path(__file__).resolve().parent.parent.parent.parent / "scenarios"


def load_nplo_scenarios() -> list[Scenario]:
    """Load the 30 NPLO metric resolution scenarios."""
    path = _scenarios_dir() / "nplo_scenarios.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Scenario(**{k: v for k, v in s.items() if k in Scenario.__dataclass_fields__}) for s in raw]


def load_graph_scenarios() -> list[Scenario]:
    """Load the graph traversal scenarios."""
    path = _scenarios_dir() / "graph" / "graph_scenarios.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Scenario(**{k: v for k, v in s.items() if k in Scenario.__dataclass_fields__}) for s in raw]


def load_all_scenarios() -> list[Scenario]:
    """Load all scenarios (NPLO metric + graph traversal)."""
    return load_nplo_scenarios() + load_graph_scenarios()


def load_golden_answers() -> dict[str, GoldenAnswer]:
    """Load golden answers indexed by scenario_id."""
    path = _scenarios_dir() / "nplo_golden_answers.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    answers = {}
    for g in raw:
        ga = GoldenAnswer(**{k: v for k, v in g.items() if k in GoldenAnswer.__dataclass_fields__})
        answers[ga.scenario_id] = ga

    # Graph scenarios: golden answers are embedded in the scenario itself
    for s in load_graph_scenarios():
        answers[s.scenario_id] = GoldenAnswer(
            scenario_id=s.scenario_id,
            expected_resolution_type=s.expected_resolution_type,
            ambiguity_expected=s.ambiguity_expected,
            gold_label=s.gold_label,
            required_scope_tables=s.required_scope_tables,
            action_policy=s.action_policy,
        )

    return answers


def load_metric_definitions() -> dict[str, MetricDefinition]:
    """Load NPLO metric semantic definitions indexed by metric_id."""
    path = _scenarios_dir() / "nplo_metric_semantics.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    metrics = {}
    for m in raw:
        md = MetricDefinition(
            metric_id=m["metric_id"],
            domain=m["domain"],
            definition_sql_ref=m["definition_sql_ref"],
            allowed_comparisons=m["allowed_comparisons"].split(";"),
            disallowed_interpretations=m["disallowed_interpretations"].split(";"),
            related_nplo_iris=m["related_nplo_iris"].split("|"),
            business_rationale=m["business_rationale"],
        )
        metrics[md.metric_id] = md
    return metrics
