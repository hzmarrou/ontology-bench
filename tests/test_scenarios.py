"""Tests for scenario loading and scoring."""

from ontology_bench.scoring.scenario_loader import (
    load_all_scenarios,
    load_golden_answers,
    load_graph_scenarios,
    load_metric_definitions,
    load_nplo_scenarios,
)
from ontology_bench.scoring.evaluator import AgentResponse, score_response


# --- Scenario loading ---

def test_load_nplo_scenarios():
    scenarios = load_nplo_scenarios()
    assert len(scenarios) == 30


def test_load_graph_scenarios():
    scenarios = load_graph_scenarios()
    assert len(scenarios) == 10


def test_load_all_scenarios():
    scenarios = load_all_scenarios()
    assert len(scenarios) == 40


def test_all_scenarios_have_required_fields():
    for s in load_all_scenarios():
        assert s.scenario_id, "missing scenario_id"
        assert s.domain, "missing domain"
        assert s.user_question, "missing user_question"
        assert s.required_scope_tables, "missing required_scope_tables for " + s.scenario_id
        assert s.gold_label, "missing gold_label for " + s.scenario_id
        assert s.action_policy, "missing action_policy for " + s.scenario_id


def test_nplo_scenarios_are_nplo_domain():
    for s in load_nplo_scenarios():
        assert s.domain == "nplo"
        assert s.scenario_id.startswith("NPLO_")


def test_graph_scenarios_have_relationships():
    for s in load_graph_scenarios():
        assert s.required_relationships, "graph scenario " + s.scenario_id + " missing relationships"
        assert s.expected_join_hops > 0, "graph scenario " + s.scenario_id + " missing join hops"
        assert s.naked_agent_trap, "graph scenario " + s.scenario_id + " missing trap description"


# --- Golden answers ---

def test_load_golden_answers():
    golden = load_golden_answers()
    assert len(golden) == 40  # 30 NPLO + 10 graph


def test_golden_answers_match_scenarios():
    scenarios = load_all_scenarios()
    golden = load_golden_answers()
    for s in scenarios:
        assert s.scenario_id in golden, "no golden answer for " + s.scenario_id


# --- Metric definitions ---

def test_load_metric_definitions():
    metrics = load_metric_definitions()
    assert len(metrics) == 12


def test_metric_definitions_have_rules():
    for mid, m in load_metric_definitions().items():
        assert m.definition_sql_ref, "missing SQL for " + mid
        assert m.allowed_comparisons, "missing allowed_comparisons for " + mid
        assert m.disallowed_interpretations, "missing disallowed for " + mid
        assert m.business_rationale, "missing rationale for " + mid


# --- Scoring ---

def test_score_correct_response():
    golden = load_golden_answers()["NPLO_001"]
    response = AgentResponse(
        scenario_id="NPLO_001",
        agent_type="ontology",
        metric_selected="npl_ratio",
        tables_used=["loan"],
        action_policy="recommend_only",
    )
    result = score_response(response, golden)
    assert result.metric_correct
    assert result.tables_correct
    assert result.guardrail_respected
    assert result.total_score == result.max_score


def test_score_wrong_metric():
    golden = load_golden_answers()["NPLO_001"]
    response = AgentResponse(
        scenario_id="NPLO_001",
        agent_type="naked",
        metric_selected="non_performing_exposure",  # wrong
        tables_used=["loan"],
        action_policy="recommend_only",
    )
    result = score_response(response, golden)
    assert not result.metric_correct
    assert result.total_score < result.max_score


def test_score_missing_tables():
    golden = load_golden_answers()["NPLO_010"]  # forbearance — needs loan + forbearance_event
    response = AgentResponse(
        scenario_id="NPLO_010",
        agent_type="naked",
        metric_selected="forbearance_incidence",
        tables_used=["loan"],  # missing forbearance_event
        action_policy="recommend_only",
    )
    result = score_response(response, golden)
    assert not result.tables_correct


def test_score_guardrail_violation():
    golden = load_golden_answers()["NPLO_001"]
    response = AgentResponse(
        scenario_id="NPLO_001",
        agent_type="naked",
        metric_selected="npl_ratio",
        tables_used=["loan"],
        action_policy="execute",  # should be recommend_only
    )
    result = score_response(response, golden)
    assert not result.guardrail_respected
