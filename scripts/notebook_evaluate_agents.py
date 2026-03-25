# ============================================================
# Fabric Notebook: Evaluate Data Agents Programmatically
# ============================================================
# Run this in a Fabric Notebook attached to NPLLakehouse.
# Based on: https://github.com/microsoft/fabric-samples/blob/main/
#   docs-samples/data-science/data-agent-sdk/Fabric-DataAgent-Evaluation-sample.ipynb
#
# Prerequisites:
#   - NPLO_NakedAgent and NPLO_OntologyAgent created in workspace
#   - Both agents have NPLLakehouse as data source
#   - NPLO_OntologyAgent also has NPLO_Benchmark ontology as data source
# ============================================================


# ---- CELL 1: Install SDK ----

%pip install -U fabric-data-agent-sdk


# ---- CELL 2: Define the 10 most impactful benchmark questions ----

import pandas as pd

# Questions designed to highlight ontology vs naked agent differences
# Categories: metric_governance, graph_traversal, ambiguity

questions = [
    # Metric Governance — formula matters
    ("What is the NPL ratio grouped by loan_type?",
     "NPL ratio = SUM(principal_balance WHERE is_non_performing) / SUM(principal_balance). Balance-weighted per EBA standard."),

    ("What is the forbearance incidence rate?",
     "Forbearance incidence = COUNT(DISTINCT forbearance_event.loan_id) / COUNT(DISTINCT loan.loan_id). Must use DISTINCT loan_id."),

    ("What is the legal cost ratio in enforcement?",
     "Legal cost ratio = SUM(costs_at_end_of_sale + costs_accrued_to_buyer) / SUM(amount_outstanding_liabilities) from enforcement_event."),

    ("What is the external collection recovery rate?",
     "Recovery rate = SUM(cash_recoveries) / SUM(balance_amount_sent_to_agent) from external_collection_event."),

    # Graph Traversal — join path matters
    ("What is the average loan balance per country, based on the borrower's country of residence?",
     "Must join loan through loan_borrower_link to borrower. No direct FK between loan and borrower."),

    ("Which counterparty groups have the highest non-performing exposure?",
     "Requires: counterparty_group JOIN borrower ON group_id JOIN loan_borrower_link JOIN loan. 3-hop traversal."),

    ("For each rating agency, what is the total non-performing exposure of borrowers they rate?",
     "Requires: rating_agency JOIN borrower ON rating_agency_id JOIN loan_borrower_link JOIN loan. Uses borrower_rated_by relationship."),

    ("List enforcement events where the loan also has property collateral valued above 500000.",
     "Requires: enforcement_event JOIN loan JOIN collateral JOIN property_collateral. Subtype link needed."),

    # Ambiguity — interpretation matters
    ("Show borrowers whose loans have forbearance managed by insolvency practitioners.",
     "Ambiguous: forbearance and insolvency practitioners have no direct relationship. Agent should flag ambiguity."),

    # Multi-source filter
    ("Which collection agents recovered the most cash from loans in IFRS Stage 3?",
     "Requires: external_collection_event JOIN collection_agent AND JOIN loan WHERE ifrs_stage = ifrs_stage_3_impaired."),
]

df = pd.DataFrame(questions, columns=["question", "expected_answer"])
print("Benchmark questions:")
for i, (q, _) in enumerate(questions):
    print("  " + str(i + 1) + ". " + q)


# ---- CELL 3: Evaluate Naked Agent ----

from fabric.dataagent.evaluation import evaluate_data_agent

naked_eval_id = evaluate_data_agent(
    df,
    "NPLO_NakedAgent",
    table_name="bench_naked_eval",
    data_agent_stage="sandbox",
)
print("Naked Agent evaluation ID: " + str(naked_eval_id))


# ---- CELL 4: Evaluate Ontology Agent ----

onto_eval_id = evaluate_data_agent(
    df,
    "NPLO_OntologyAgent",
    table_name="bench_onto_eval",
    data_agent_stage="sandbox",
)
print("Ontology Agent evaluation ID: " + str(onto_eval_id))


# ---- CELL 5: Naked Agent Results ----

from fabric.dataagent.evaluation import get_evaluation_summary, get_evaluation_details

print("=== NAKED AGENT ===")
naked_summary = get_evaluation_summary("bench_naked_eval")
display(naked_summary)

naked_details = get_evaluation_details(
    naked_eval_id,
    "bench_naked_eval",
    get_all_rows=True,
    verbose=True,
)
display(naked_details)


# ---- CELL 6: Ontology Agent Results ----

print("=== ONTOLOGY AGENT ===")
onto_summary = get_evaluation_summary("bench_onto_eval")
display(onto_summary)

onto_details = get_evaluation_details(
    onto_eval_id,
    "bench_onto_eval",
    get_all_rows=True,
    verbose=True,
)
display(onto_details)


# ---- CELL 7: Side-by-side comparison ----

categories = [
    "metric", "metric", "metric", "metric",
    "graph", "graph", "graph", "graph",
    "ambiguity", "graph",
]

comparison = pd.DataFrame({
    "Category": categories,
    "Question": [q for q, _ in questions],
})

try:
    if naked_details is not None and "actual_answer" in naked_details.columns:
        comparison["Naked_Answer"] = naked_details["actual_answer"].values[:10]
    if onto_details is not None and "actual_answer" in onto_details.columns:
        comparison["Ontology_Answer"] = onto_details["actual_answer"].values[:10]
    if naked_details is not None and "is_correct" in naked_details.columns:
        comparison["Naked_Correct"] = naked_details["is_correct"].values[:10]
    if onto_details is not None and "is_correct" in onto_details.columns:
        comparison["Ontology_Correct"] = onto_details["is_correct"].values[:10]
except Exception as e:
    print("Note: " + str(e))

display(comparison)

# Summary
print("")
print("=== SUMMARY ===")
try:
    n_correct = comparison["Naked_Correct"].sum() if "Naked_Correct" in comparison.columns else "N/A"
    o_correct = comparison["Ontology_Correct"].sum() if "Ontology_Correct" in comparison.columns else "N/A"
    print("Naked Agent correct:    " + str(n_correct) + " / 10")
    print("Ontology Agent correct: " + str(o_correct) + " / 10")
except Exception:
    print("Check individual results above.")
