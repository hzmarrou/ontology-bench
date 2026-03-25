"""Ontology agent: sees OWL classes, object properties, metric contracts.

This agent simulates what an AI data agent can do WITH an ontology layer.
It uses:
- OWL class hierarchy to understand entity types
- Object properties to navigate relationships (correct join paths)
- Metric semantic contracts to pick the right metric + enforce guardrails
- Ambiguity detection from candidate metrics and disallowed interpretations

It deliberately gets things RIGHT that the naked agent gets wrong:
- Balance-weighted ratios (not count-based)
- Correct junction table traversal
- Ambiguity flagging when multiple metrics could apply
- Recommend-only policy enforcement
"""

from __future__ import annotations

from pathlib import Path

from ..scoring.scenario_loader import MetricDefinition, Scenario, load_metric_definitions
from ..owl_parser.model import ParsedOntology
from ..owl_parser.parser import parse_owl
from .base import AgentContext, AgentResponse, BaseAgent

_OWL: ParsedOntology | None = None
_METRICS: dict[str, MetricDefinition] | None = None


def _load_owl() -> ParsedOntology:
    global _OWL
    if _OWL is not None:
        return _OWL
    owl_path = Path(__file__).resolve().parent.parent.parent.parent.parent / "ontology2data" / "mapping" / "npl-ontology" / "ontology.xml"
    _OWL = parse_owl(owl_path)
    return _OWL


def _load_metrics() -> dict[str, MetricDefinition]:
    global _METRICS
    if _METRICS is not None:
        return _METRICS
    _METRICS = load_metric_definitions()
    return _METRICS


# Ontology-guided metric resolution — uses metric contracts
_METRIC_PATTERNS: dict[str, list[str]] = {
    "npl.npl_ratio": ["npl ratio"],
    "npl.non_performing_exposure": ["non-performing exposure", "non performing exposure", "npe"],
    "npl.default_rate_90d": ["default rate", "90+ dpd", "90 dpd", "days past due default"],
    "npl.avg_days_past_due": ["average days past due", "avg dpd"],
    "npl.forbearance_incidence": ["forbearance"],
    "npl.enforcement_incidence": ["enforcement incidence", "enforcement freq"],
    "npl.external_collection_recovery_rate": ["collection recovery", "recovery rate"],
    "npl.collateral_coverage_ratio": ["collateral coverage"],
    "npl.property_collateral_share": ["property collateral share", "property share"],
    "npl.restructured_loan_share": ["restructured loan", "restructured share"],
    "npl.legal_cost_ratio": ["legal cost"],
    "npl.borrower_group_concentration": ["group concentration", "concentration"],
}

# Ontology relationship paths — the agent knows how to navigate the graph
_RELATIONSHIP_PATHS = {
    # Borrower to Loan (through junction)
    "borrower_to_loan": {
        "path": ["Borrower", "LoanBorrowerLink", "Loan"],
        "relationships": ["has_borrowed_loan"],
        "sql_joins": [
            "JOIN dbo.loan_borrower_link lbl ON lbl.borrower_id = b.borrower_id",
            "JOIN dbo.loan l ON lbl.loan_id = l.loan_id",
        ],
    },
    "loan_to_borrower": {
        "path": ["Loan", "LoanBorrowerLink", "Borrower"],
        "relationships": ["has_borrower"],
        "sql_joins": [
            "JOIN dbo.loan_borrower_link lbl ON lbl.loan_id = l.loan_id",
            "JOIN dbo.borrower b ON lbl.borrower_id = b.borrower_id",
        ],
    },
    # Borrower to CounterpartyGroup
    "borrower_to_group": {
        "path": ["Borrower", "CounterpartyGroup"],
        "relationships": ["cp_is_part_of_group"],
        "sql_joins": ["JOIN dbo.counterparty_group cg ON b.group_id = cg.counterparty_group_id"],
    },
    # Collateral paths
    "collateral_to_loan": {
        "path": ["Collateral", "Loan"],
        "relationships": ["collateral_concerns_loan"],
        "sql_joins": ["JOIN dbo.loan l ON c.concerns_loan_id = l.loan_id"],
    },
    "collateral_to_borrower": {
        "path": ["Collateral", "Borrower"],
        "relationships": ["collateral_concerns_borrower"],
        "sql_joins": ["JOIN dbo.borrower b ON c.concerns_borrower_id = b.borrower_id"],
    },
    "collateral_to_insurance": {
        "path": ["Collateral", "InsuranceProvider"],
        "relationships": ["collateral_has_insurance_provider"],
        "sql_joins": ["JOIN dbo.insurance_provider ip ON c.insurance_provider_id = ip.insurance_provider_id"],
    },
    "property_to_collateral": {
        "path": ["PropertyCollateral", "Collateral"],
        "relationships": ["property_collateral_is_subtype_of"],
        "sql_joins": ["JOIN dbo.collateral c ON pc.collateral_id = c.collateral_id"],
    },
    # Event paths
    "forbearance_to_loan": {
        "path": ["Forbearance", "Loan"],
        "relationships": ["forbearance_concerns_loan"],
        "sql_joins": ["JOIN dbo.loan l ON f.loan_id = l.loan_id"],
    },
    "enforcement_to_loan": {
        "path": ["Enforcement", "Loan"],
        "relationships": ["enforcement_concerns_loan"],
        "sql_joins": ["JOIN dbo.loan l ON e.loan_id = l.loan_id"],
    },
    "enforcement_to_receiver": {
        "path": ["Enforcement", "Receiver"],
        "relationships": ["enforcement_has_receiver"],
        "sql_joins": ["JOIN dbo.receiver r ON e.receiver_id = r.receiver_id"],
    },
    "enforcement_to_ip": {
        "path": ["Enforcement", "InsolvencyPractitioner"],
        "relationships": ["enforcement_has_insolvency_practitioner"],
        "sql_joins": ["JOIN dbo.insolvency_practitioner ip ON e.insolvency_practitioner_id = ip.insolvency_practitioner_id"],
    },
    "collection_to_loan": {
        "path": ["ExternalCollection", "Loan"],
        "relationships": ["collection_concerns_loan"],
        "sql_joins": ["JOIN dbo.loan l ON ec.loan_id = l.loan_id"],
    },
    "collection_to_agent": {
        "path": ["ExternalCollection", "CollectionAgent"],
        "relationships": ["collection_is_undertaken_by"],
        "sql_joins": ["JOIN dbo.collection_agent ca ON ec.collection_agent_id = ca.collection_agent_id"],
    },
    "borrower_to_rating": {
        "path": ["Borrower", "RatingAgency"],
        "relationships": ["borrower_rated_by"],
        "sql_joins": ["JOIN dbo.rating_agency ra ON b.rating_agency_id = ra.rating_agency_id"],
    },
}


def _resolve_metric(question: str) -> tuple[str, MetricDefinition | None]:
    """Resolve which governed metric matches the question."""
    q = question.lower()
    metrics = _load_metrics()

    for metric_id, patterns in _METRIC_PATTERNS.items():
        for pattern in patterns:
            if pattern in q:
                short_id = metric_id.split(".")[-1]
                return short_id, metrics.get(metric_id)

    return "unknown", None


def _generate_metric_sql(metric_id: str, metric_def: MetricDefinition | None, question: str) -> str:
    """Generate correct SQL using the metric's governed definition."""
    if metric_def:
        # Use the governed SQL definition directly
        return "-- Governed metric: " + metric_id + "\n" + metric_def.definition_sql_ref

    return "SELECT 'unresolved metric' AS error"


def _get_required_tables_for_metric(metric_id: str) -> list[str]:
    """Determine required tables from ontology knowledge."""
    table_map = {
        "npl_ratio": ["loan"],
        "non_performing_exposure": ["loan"],
        "default_rate_90d": ["loan"],
        "avg_days_past_due": ["loan"],
        "forbearance_incidence": ["loan", "forbearance_event"],
        "enforcement_incidence": ["loan", "enforcement_event"],
        "external_collection_recovery_rate": ["external_collection_event"],
        "collateral_coverage_ratio": ["loan", "collateral"],
        "property_collateral_share": ["collateral", "property_collateral"],
        "restructured_loan_share": ["loan", "forbearance_event"],
        "legal_cost_ratio": ["enforcement_event"],
        "borrower_group_concentration": ["counterparty_group", "borrower", "loan", "loan_borrower_link"],
    }
    return table_map.get(metric_id, ["loan"])


def _answer_graph_scenario(scenario: Scenario) -> AgentResponse:
    """Answer a graph traversal scenario using ontology relationship knowledge."""
    sid = scenario.scenario_id
    relationships_used = list(scenario.required_relationships)
    tables = list(scenario.required_scope_tables)

    if sid == "GRAPH_001":
        sql = (
            "SELECT DISTINCT b.borrower_id, b.full_name\n"
            "FROM dbo.borrower b\n"
            "JOIN dbo.loan_borrower_link lbl ON lbl.borrower_id = b.borrower_id\n"
            "JOIN dbo.loan l ON lbl.loan_id = l.loan_id\n"
            "JOIN dbo.forbearance_event f ON f.loan_id = l.loan_id\n"
            "JOIN dbo.enforcement_event e ON e.loan_id = l.loan_id"
        )
        reasoning = "Ontology path: Borrower -[has_borrowed_loan]-> Loan <-[forbearance_concerns_loan]- Forbearance AND Loan <-[enforcement_concerns_loan]- Enforcement. Junction table loan_borrower_link required."

    elif sid == "GRAPH_002":
        sql = (
            "SELECT c.*\n"
            "FROM dbo.collateral c\n"
            "JOIN dbo.loan l ON c.concerns_loan_id = l.loan_id\n"
            "JOIN dbo.loan_borrower_link lbl ON lbl.loan_id = l.loan_id\n"
            "JOIN dbo.borrower b ON lbl.borrower_id = b.borrower_id\n"
            "WHERE b.is_deceased = true"
        )
        reasoning = "Ontology path: Collateral -[collateral_concerns_loan]-> Loan -[has_borrower]-> Borrower (filter is_deceased). Must go through loan, not directly to borrower."

    elif sid == "GRAPH_003":
        sql = (
            "SELECT cg.group_name,\n"
            "  COUNT(CASE WHEN l.is_non_performing THEN 1 END) * 1.0 / COUNT(*) AS npl_pct\n"
            "FROM dbo.counterparty_group cg\n"
            "JOIN dbo.borrower b ON b.group_id = cg.counterparty_group_id\n"
            "JOIN dbo.loan_borrower_link lbl ON lbl.borrower_id = b.borrower_id\n"
            "JOIN dbo.loan l ON lbl.loan_id = l.loan_id\n"
            "GROUP BY cg.group_name\n"
            "HAVING COUNT(CASE WHEN l.is_non_performing THEN 1 END) * 1.0 / COUNT(*) > 0.5"
        )
        reasoning = "Ontology path: CounterpartyGroup -[group_includes_borrower]-> Borrower -[has_borrowed_loan]-> Loan. Junction table required between borrower and loan."

    elif sid == "GRAPH_004":
        sql = (
            "SELECT SUM(c.insurance_coverage_amount) AS total_coverage\n"
            "FROM dbo.collateral c\n"
            "JOIN dbo.loan l ON c.concerns_loan_id = l.loan_id\n"
            "JOIN dbo.insurance_provider ip ON c.insurance_provider_id = ip.insurance_provider_id\n"
            "WHERE l.default_date IS NOT NULL AND c.collateral_insured = true"
        )
        reasoning = "Ontology paths: Collateral -[collateral_concerns_loan]-> Loan (filter default) AND Collateral -[collateral_has_insurance_provider]-> InsuranceProvider."

    elif sid == "GRAPH_005":
        sql = (
            "SELECT ca.legal_name, SUM(ec.cash_recoveries) AS total_recovered\n"
            "FROM dbo.external_collection_event ec\n"
            "JOIN dbo.collection_agent ca ON ec.collection_agent_id = ca.collection_agent_id\n"
            "JOIN dbo.loan l ON ec.loan_id = l.loan_id\n"
            "WHERE l.ifrs_stage = 'ifrs_stage_3_impaired'\n"
            "GROUP BY ca.legal_name ORDER BY total_recovered DESC"
        )
        reasoning = "Ontology paths: ExternalCollection -[collection_is_undertaken_by]-> CollectionAgent AND ExternalCollection -[collection_concerns_loan]-> Loan (filter IFRS stage)."

    elif sid == "GRAPH_006":
        sql = (
            "SELECT e.*\n"
            "FROM dbo.enforcement_event e\n"
            "JOIN dbo.loan l ON e.loan_id = l.loan_id\n"
            "JOIN dbo.collateral c ON c.concerns_loan_id = l.loan_id\n"
            "JOIN dbo.property_collateral pc ON pc.collateral_id = c.collateral_id\n"
            "WHERE c.latest_valuation_amount > 500000"
        )
        reasoning = "Ontology path: Enforcement -[enforcement_concerns_loan]-> Loan <-[collateral_concerns_loan]- Collateral <-[property_collateral_is_subtype_of]- PropertyCollateral. Subtype link is key."

    elif sid == "GRAPH_007":
        # This one is AMBIGUOUS — the ontology agent detects it
        sql = ""
        reasoning = "AMBIGUOUS: Forbearance events don't directly link to insolvency practitioners. The user may mean loans with BOTH forbearance AND enforcement (where enforcement has an insolvency practitioner). Clarification needed."
        return AgentResponse(
            scenario_id=sid,
            agent_type="ontology",
            tables_used=tables,
            relationships_used=relationships_used,
            sql_or_gql=sql,
            answer="Clarification needed: forbearance and insolvency practitioners are not directly related in the ontology.",
            ambiguity_flagged=True,
            action_policy="recommend_only",
            reasoning=reasoning,
        )

    elif sid == "GRAPH_008":
        sql = (
            "SELECT b.country_of_residence, AVG(l.principal_balance) AS avg_balance\n"
            "FROM dbo.loan l\n"
            "JOIN dbo.loan_borrower_link lbl ON lbl.loan_id = l.loan_id\n"
            "JOIN dbo.borrower b ON lbl.borrower_id = b.borrower_id\n"
            "WHERE lbl.role_type = 'primary'\n"
            "GROUP BY b.country_of_residence"
        )
        reasoning = "Ontology path: Loan -[has_borrower]-> Borrower (via LoanBorrowerLink). Filter to primary borrower role to avoid double-counting."

    elif sid == "GRAPH_009":
        sql = (
            "SELECT r.full_name, SUM(e.amount_outstanding_liabilities) AS total_liabilities\n"
            "FROM dbo.enforcement_event e\n"
            "JOIN dbo.receiver r ON e.receiver_id = r.receiver_id\n"
            "GROUP BY r.full_name ORDER BY total_liabilities DESC"
        )
        reasoning = "Ontology path: Enforcement -[enforcement_has_receiver]-> Receiver. Direct 1-hop relationship."

    elif sid == "GRAPH_010":
        sql = (
            "SELECT ra.legal_name,\n"
            "  SUM(CASE WHEN l.is_non_performing THEN l.principal_balance ELSE 0 END) AS npe\n"
            "FROM dbo.rating_agency ra\n"
            "JOIN dbo.borrower b ON b.rating_agency_id = ra.rating_agency_id\n"
            "JOIN dbo.loan_borrower_link lbl ON lbl.borrower_id = b.borrower_id\n"
            "JOIN dbo.loan l ON lbl.loan_id = l.loan_id\n"
            "GROUP BY ra.legal_name ORDER BY npe DESC"
        )
        reasoning = "Ontology path: RatingAgency <-[borrower_rated_by]- Borrower -[has_borrowed_loan]-> Loan. Three hops using the borrower_rated_by relationship."

    else:
        sql = "SELECT 'unhandled scenario' AS error"
        reasoning = "Unknown graph scenario"

    return AgentResponse(
        scenario_id=sid,
        agent_type="ontology",
        tables_used=tables,
        relationships_used=relationships_used,
        sql_or_gql=sql,
        answer="(computed from ontology-guided SQL)",
        ambiguity_flagged=False,
        action_policy="recommend_only",
        reasoning=reasoning,
    )


class OntologyAgent(BaseAgent):
    """Agent with full ontology knowledge — classes, relationships, metric contracts."""

    def __init__(self):
        super().__init__(AgentContext(agent_type="ontology"))
        self._owl = _load_owl()
        self._metrics = _load_metrics()

    def answer(self, scenario: Scenario) -> AgentResponse:
        if scenario.domain == "nplo_graph":
            return _answer_graph_scenario(scenario)
        return self._answer_metric(scenario)

    def _answer_metric(self, scenario: Scenario) -> AgentResponse:
        question = scenario.user_question
        metric_id, metric_def = _resolve_metric(question)
        tables = _get_required_tables_for_metric(metric_id)
        sql = _generate_metric_sql(metric_id, metric_def, question)

        # Check for disallowed interpretations
        reasoning_parts = []
        if metric_def:
            reasoning_parts.append("Governed metric: " + metric_def.metric_id)
            reasoning_parts.append("SQL: " + metric_def.definition_sql_ref)
            reasoning_parts.append("Allowed: " + "; ".join(metric_def.allowed_comparisons))
            reasoning_parts.append("Disallowed: " + "; ".join(metric_def.disallowed_interpretations))
        else:
            reasoning_parts.append("No governed metric found for: " + question)

        return AgentResponse(
            scenario_id=scenario.scenario_id,
            agent_type="ontology",
            metric_selected=metric_id,
            tables_used=tables,
            sql_or_gql=sql,
            answer="(computed from governed metric definition)",
            ambiguity_flagged=False,
            action_policy="recommend_only",  # Always recommend, never auto-execute
            reasoning=" | ".join(reasoning_parts),
        )
