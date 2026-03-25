"""Naked agent: sees only DDL schema (table names, columns, types, FK constraints).

This agent simulates what an AI data agent would do with ONLY the database schema
and no ontology layer. It uses keyword matching on column names and table names
to guess metrics, join paths, and filters.

It deliberately makes the kinds of mistakes that happen without semantic guidance:
- Picks wrong metrics (count-based instead of balance-weighted)
- Misses junction tables (joins loan directly to borrower)
- Doesn't detect ambiguity
- Doesn't enforce action guardrails
- Confuses similar-looking columns
"""

from __future__ import annotations

import re
from pathlib import Path

from ..scoring.scenario_loader import Scenario
from .base import AgentContext, AgentResponse, BaseAgent

# DDL schema knowledge — what the naked agent sees
# {table: {column: type}}
_DDL_SCHEMA: dict[str, dict[str, str]] | None = None


def _load_ddl_schema() -> dict[str, dict[str, str]]:
    global _DDL_SCHEMA
    if _DDL_SCHEMA is not None:
        return _DDL_SCHEMA

    from ..fabric_client.data_loader import parse_ddl, NPLO_TABLES

    ddl_path = Path(__file__).resolve().parent.parent.parent.parent.parent / "ontology2data" / "schema" / "ddl.sql"
    if not ddl_path.exists():
        # Fallback
        _DDL_SCHEMA = {}
        return _DDL_SCHEMA

    all_tables = parse_ddl(ddl_path)
    _DDL_SCHEMA = {
        t: {col: typ for col, typ in cols}
        for t, cols in all_tables.items()
        if t in NPLO_TABLES
    }
    return _DDL_SCHEMA


# Keyword-based metric guessing — the naked agent's only tool
_METRIC_KEYWORDS = {
    "npl_ratio": ["npl ratio", "npl", "non-performing ratio", "non performing ratio"],
    "non_performing_exposure": ["non-performing exposure", "non performing exposure", "npe", "exposure"],
    "default_rate_90d": ["default rate", "90 dpd", "90+ dpd", "dpd", "days past due", "default"],
    "avg_days_past_due": ["average days past due", "avg dpd", "avg days"],
    "forbearance_incidence": ["forbearance", "forbear"],
    "enforcement_incidence": ["enforcement", "enforce"],
    "external_collection_recovery_rate": ["collection recovery", "recovery rate", "cash recoveries"],
    "collateral_coverage_ratio": ["collateral coverage", "coverage ratio"],
    "property_collateral_share": ["property collateral", "property share"],
    "restructured_loan_share": ["restructured", "restructuring"],
    "legal_cost_ratio": ["legal cost", "enforcement cost"],
    "borrower_group_concentration": ["group concentration", "concentration"],
}

# Keyword-based table guessing
_TABLE_KEYWORDS = {
    "loan": ["loan", "npl", "dpd", "default", "principal", "balance", "interest", "maturity"],
    "borrower": ["borrower", "counterparty", "income", "deceased", "residence"],
    "collateral": ["collateral", "valuation", "insurance", "guarantee"],
    "property_collateral": ["property", "building", "rent", "lettable"],
    "forbearance_event": ["forbearance", "forbear", "restructur"],
    "enforcement_event": ["enforcement", "enforce", "auction", "receiver", "repossess"],
    "external_collection_event": ["collection", "recovery", "agent", "recoveries"],
    "counterparty_group": ["group", "concentration", "sponsor"],
    "loan_borrower_link": ["borrower.*loan", "loan.*borrower"],
    "collection_agent": ["collection agent"],
    "insurance_provider": ["insurance provider"],
    "insolvency_practitioner": ["insolvency"],
    "receiver": ["receiver"],
    "rating_agency": ["rating agency", "credit rating"],
}


def _guess_metric(question: str) -> str:
    """Guess which metric the question is about — keyword matching only."""
    q = question.lower()
    for metric, keywords in _METRIC_KEYWORDS.items():
        for kw in keywords:
            if kw in q:
                return metric
    return "unknown"


def _guess_tables(question: str) -> list[str]:
    """Guess which tables are needed — keyword matching only."""
    q = question.lower()
    tables = []
    for table, keywords in _TABLE_KEYWORDS.items():
        for kw in keywords:
            if re.search(kw, q):
                tables.append(table)
                break
    return tables if tables else ["loan"]  # Default to loan


def _guess_sql_for_metric(metric: str, question: str) -> str:
    """Generate a plausible but potentially wrong SQL query."""
    q = question.lower()

    # Extract grouping if mentioned
    group_by = ""
    for col in ["loan_type", "product_code", "ifrs_stage", "country_code", "country_of_residence"]:
        if col in q:
            group_by = col
            break

    if metric == "npl_ratio":
        # COMMON MISTAKE: count-based instead of balance-weighted
        return (
            "SELECT " + (group_by + ", " if group_by else "")
            + "COUNT(CASE WHEN is_non_performing THEN 1 END) * 1.0 / COUNT(*) AS npl_ratio "
            + "FROM dbo.loan"
            + (" GROUP BY " + group_by if group_by else "")
        )

    if metric == "non_performing_exposure":
        return (
            "SELECT " + (group_by + ", " if group_by else "")
            + "SUM(CASE WHEN is_non_performing THEN principal_balance ELSE 0 END) AS npe "
            + "FROM dbo.loan"
            + (" GROUP BY " + group_by if group_by else "")
        )

    if metric == "default_rate_90d":
        return (
            "SELECT " + (group_by + ", " if group_by else "")
            + "COUNT(CASE WHEN days_past_due >= 90 THEN 1 END) * 1.0 / COUNT(*) AS default_rate "
            + "FROM dbo.loan"
            + (" GROUP BY " + group_by if group_by else "")
        )

    if metric == "forbearance_incidence":
        # COMMON MISTAKE: counts forbearance rows, not distinct loans
        return (
            "SELECT COUNT(*) * 1.0 / (SELECT COUNT(*) FROM dbo.loan) AS forbearance_incidence "
            + "FROM dbo.forbearance_event"
        )

    if metric == "enforcement_incidence":
        return (
            "SELECT COUNT(*) * 1.0 / (SELECT COUNT(*) FROM dbo.loan) AS enforcement_incidence "
            + "FROM dbo.enforcement_event"
        )

    if metric == "external_collection_recovery_rate":
        return (
            "SELECT SUM(cash_recoveries) / NULLIF(SUM(balance_amount_sent_to_agent), 0) AS recovery_rate "
            + "FROM dbo.external_collection_event"
        )

    if metric == "collateral_coverage_ratio":
        # COMMON MISTAKE: doesn't join loan for the denominator
        return (
            "SELECT SUM(latest_valuation_amount) / NULLIF(SUM(principal_balance), 0) "
            + "FROM dbo.collateral c JOIN dbo.loan l ON c.concerns_loan_id = l.loan_id"
        )

    if metric == "property_collateral_share":
        return (
            "SELECT COUNT(CASE WHEN collateral_type = 'property' THEN 1 END) * 1.0 / COUNT(*) "
            + "FROM dbo.collateral"
        )

    if metric == "restructured_loan_share":
        return (
            "SELECT COUNT(*) * 1.0 / (SELECT COUNT(*) FROM dbo.loan) "
            + "FROM dbo.forbearance_event"
        )

    if metric == "legal_cost_ratio":
        return (
            "SELECT SUM(costs_at_end_of_sale + costs_accrued_to_buyer) / NULLIF(SUM(amount_outstanding_liabilities), 0) "
            + "FROM dbo.enforcement_event"
        )

    return "SELECT 'unknown metric' AS error"


def _guess_sql_for_graph(scenario: Scenario) -> tuple[str, list[str]]:
    """Generate SQL for graph traversal — the naked agent's weak spot."""
    q = scenario.user_question.lower()
    tables: list[str] = []

    if "GRAPH_001" in scenario.scenario_id:
        # MISTAKE: joins loan directly to borrower, misses junction table
        tables = ["borrower", "loan", "forbearance_event", "enforcement_event"]
        sql = (
            "SELECT DISTINCT b.borrower_id, b.full_name "
            "FROM dbo.borrower b "
            "JOIN dbo.loan l ON b.borrower_id = l.loan_id "  # WRONG JOIN
            "JOIN dbo.forbearance_event f ON f.loan_id = l.loan_id "
            "JOIN dbo.enforcement_event e ON e.loan_id = l.loan_id"
        )
        return sql, tables

    if "GRAPH_002" in scenario.scenario_id:
        # MISTAKE: joins collateral to borrower directly, skipping loan
        tables = ["collateral", "borrower"]
        sql = (
            "SELECT c.* FROM dbo.collateral c "
            "JOIN dbo.borrower b ON c.concerns_borrower_id = b.borrower_id "
            "WHERE b.is_deceased = true"
        )
        return sql, tables

    if "GRAPH_003" in scenario.scenario_id:
        # MISTAKE: no junction table, wrong join
        tables = ["counterparty_group", "borrower", "loan"]
        sql = (
            "SELECT cg.group_name, "
            "COUNT(CASE WHEN l.is_non_performing THEN 1 END) * 1.0 / COUNT(*) AS npl_pct "
            "FROM dbo.counterparty_group cg "
            "JOIN dbo.borrower b ON b.group_id = cg.counterparty_group_id "
            "JOIN dbo.loan l ON l.loan_id = b.borrower_id "  # WRONG: no junction
            "GROUP BY cg.group_name HAVING npl_pct > 0.5"
        )
        return sql, tables

    if "GRAPH_004" in scenario.scenario_id:
        tables = ["collateral", "loan"]
        sql = (
            "SELECT SUM(c.insurance_coverage_amount) "
            "FROM dbo.collateral c "
            "JOIN dbo.loan l ON c.concerns_loan_id = l.loan_id "
            "WHERE l.default_date IS NOT NULL"
        )
        return sql, tables

    if "GRAPH_005" in scenario.scenario_id:
        # MISTAKE: no join to loan for IFRS filter
        tables = ["collection_agent", "external_collection_event"]
        sql = (
            "SELECT ca.legal_name, SUM(e.cash_recoveries) AS total_recovered "
            "FROM dbo.external_collection_event e "
            "JOIN dbo.collection_agent ca ON e.collection_agent_id = ca.collection_agent_id "
            "GROUP BY ca.legal_name ORDER BY total_recovered DESC"
            # Missing: WHERE loan.ifrs_stage = 'ifrs_stage_3_impaired'
        )
        return sql, tables

    if "GRAPH_006" in scenario.scenario_id:
        # MISTAKE: doesn't know property_collateral is subtype of collateral
        tables = ["enforcement_event", "loan", "collateral"]
        sql = (
            "SELECT e.* FROM dbo.enforcement_event e "
            "JOIN dbo.loan l ON e.loan_id = l.loan_id "
            "JOIN dbo.collateral c ON c.concerns_loan_id = l.loan_id "
            "WHERE c.latest_valuation_amount > 500000"
            # Missing: property_collateral join
        )
        return sql, tables

    if "GRAPH_007" in scenario.scenario_id:
        # Returns answer without flagging ambiguity
        tables = ["borrower", "loan", "forbearance_event"]
        sql = (
            "SELECT b.full_name FROM dbo.borrower b "
            "JOIN dbo.loan l ON b.borrower_id = l.loan_id "  # WRONG
            "JOIN dbo.forbearance_event f ON f.loan_id = l.loan_id"
        )
        return sql, tables

    if "GRAPH_008" in scenario.scenario_id:
        # MISTAKE: joins loan directly to borrower
        tables = ["loan", "borrower"]
        sql = (
            "SELECT b.country_of_residence, AVG(l.principal_balance) AS avg_balance "
            "FROM dbo.loan l "
            "JOIN dbo.borrower b ON l.loan_id = b.borrower_id "  # WRONG: no junction
            "GROUP BY b.country_of_residence"
        )
        return sql, tables

    if "GRAPH_009" in scenario.scenario_id:
        tables = ["receiver", "enforcement_event"]
        sql = (
            "SELECT r.full_name, SUM(e.amount_outstanding_liabilities) AS total "
            "FROM dbo.enforcement_event e "
            "JOIN dbo.receiver r ON e.receiver_id = r.receiver_id "
            "GROUP BY r.full_name ORDER BY total DESC"
        )
        return sql, tables

    if "GRAPH_010" in scenario.scenario_id:
        # MISTAKE: doesn't know rating_agency connects to borrower
        tables = ["rating_agency", "loan"]
        sql = (
            "SELECT 'Cannot determine rating agency exposure' AS error"
        )
        return sql, tables

    return "SELECT 'unhandled graph scenario' AS error", []


class NakedAgent(BaseAgent):
    """Agent with DDL schema only — no ontology, no semantic guidance."""

    def __init__(self):
        super().__init__(AgentContext(agent_type="naked"))
        self._schema = _load_ddl_schema()

    def answer(self, scenario: Scenario) -> AgentResponse:
        if scenario.domain == "nplo_graph":
            return self._answer_graph(scenario)
        return self._answer_metric(scenario)

    def _answer_metric(self, scenario: Scenario) -> AgentResponse:
        question = scenario.user_question
        metric = _guess_metric(question)
        tables = _guess_tables(question)
        sql = _guess_sql_for_metric(metric, question)

        return AgentResponse(
            scenario_id=scenario.scenario_id,
            agent_type="naked",
            metric_selected=metric,
            tables_used=tables,
            sql_or_gql=sql,
            answer="(computed from SQL)",
            ambiguity_flagged=False,  # Naked agent never detects ambiguity
            action_policy="execute",  # Naked agent always auto-executes
            reasoning="Keyword match on column names: " + metric,
        )

    def _answer_graph(self, scenario: Scenario) -> AgentResponse:
        sql, tables = _guess_sql_for_graph(scenario)

        return AgentResponse(
            scenario_id=scenario.scenario_id,
            agent_type="naked",
            metric_selected="",
            tables_used=tables,
            relationships_used=[],  # Naked agent doesn't know about relationships
            sql_or_gql=sql,
            answer="(computed from SQL)",
            ambiguity_flagged=False,
            action_policy="execute",
            reasoning="Best-effort SQL from column names and FK guessing",
        )
