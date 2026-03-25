# Findings: ontology-bench

Documented observations from running the benchmark against real Fabric Data Agents.

---

## Finding 001: GQL Cannot Replace SQL for Metric Calculations

**Date:** 2026-03-25
**Phase:** Phase 7 — Live Agent Testing
**Severity:** Design Insight

### What Happened

When the NPLO_OntologyAgent was asked *"What is the NPL ratio grouped by loan_type?"*, it attempted to compute the metric through the **GQL graph query engine** instead of SQL. GQL does not support `CASE WHEN` expressions, so the query failed:

> "The CASE WHEN expressions required for conditional summing are not currently supported in the underlying ontology query engine."

Meanwhile, the NPLO_NakedAgent used SQL against the lakehouse and returned the correct balance-weighted result.

### Why This Matters

The Fabric Data Agent treats the ontology as a **query engine** — it routes questions to GQL when a graph is available. But GQL is a graph traversal language, not a calculation language. It excels at:
- Finding connected entities (multi-hop paths)
- Filtering by node properties
- Discovering relationships

It cannot do:
- `CASE WHEN` conditional aggregation
- `SUM` / `AVG` with complex filters
- Ratio calculations (NPL ratio = SUM/SUM)
- Window functions

### The Right Architecture

The ontology should act as a **knowledge layer**, not a query engine:

```
User Question
     |
     v
[Stage 1: UNDERSTAND via Ontology]
  - Resolve metric: "NPL ratio" -> npl.npl_ratio
  - Get governed formula: SUM(principal_balance WHERE is_non_performing) / SUM(principal_balance)
  - Identify required tables: loan
  - Check guardrails: recommend_only, balance-weighted not count-based
     |
     v
[Stage 2: COMPUTE via SQL]
  - Generate correct SQL using ontology knowledge
  - Execute against lakehouse SQL endpoint
  - Return result with reasoning
```

### Implication for Agent Design

The AI instructions for the ontology agent should explicitly state:
- Use the ontology to **understand** relationships, metrics, and join paths
- Always generate **SQL** against the lakehouse for execution
- Use **GQL only** for graph traversal questions (find connected entities, navigate paths)
- Never use GQL for calculations, aggregations, or ratios

### Status

Open — agent instructions need to be updated to enforce this two-stage pattern.

---

## Finding 002: Naked Agent Is Smarter Than Expected on Simple Metrics

**Date:** 2026-03-25
**Phase:** Phase 7 — Live Agent Testing

### What Happened

When the NPLO_NakedAgent was asked *"What is the NPL ratio grouped by loan_type?"*, it returned:
- Corporate loans: NPL ratio ~16.80%
- Personal loans: NPL ratio ~15.12%
- Description: "proportion of non-performing loan **balances** to the total loan **balance**"

This is the **correct balance-weighted formula**, not the count-based ratio our simulated naked agent predicted.

### Why This Matters

The Fabric Data Agent uses an LLM (likely GPT-4) under the hood, not keyword matching. The LLM can:
- Infer from column names that `principal_balance` is the right column for weighting
- Understand that `is_non_performing` is a boolean filter
- Generate correct SQL from schema inspection alone

Our rule-based simulated naked agent (Phase 6) assumed keyword matching and produced count-based ratios. The real LLM-powered naked agent is smarter.

### What the Ontology Still Adds

Even though the naked agent got this simple metric right, the ontology still provides:
1. **Governed definitions** — the ontology agent *knows* it's EBA field 7.023, not just a good guess
2. **Disallowed interpretations** — "Do not substitute count-based numerator" is enforced by contract, not LLM judgment
3. **Guardrails** — the ontology agent recommends instead of auto-executing
4. **Consistency** — an LLM might get it right 90% of the time; the ontology makes it 100%

The real value of the ontology shows up on **harder questions** — multi-hop traversals, ambiguous terms, and action decisions — not on simple single-table metrics.

### Implication for Benchmark Design

The simulated agents (Phase 6) should be updated to better reflect real LLM behavior:
- The naked agent is stronger than keyword matching on simple metrics
- The comparison should focus on graph traversal, ambiguity, and guardrails
- Single-table metric questions may show a tie — that's an honest finding

### Status

Documented. Simulated agents may be updated in a future iteration.

---

## Finding 003: Time-Based Filters Fail on Synthetic Data

**Date:** 2026-03-25
**Phase:** Phase 7 — Live Agent Testing

### What Happened

When the naked agent was asked *"What is the NPL ratio for last month grouped by loan_type?"*, it returned:

> "No data was found for the last month..."

The data is synthetic with dates spread across 2019-2026. "Last month" (February 2026) may have few or no matching records depending on which date column the agent filtered on (`created_at`, `origination_date`, etc.).

### Why This Matters

Synthetic benchmark data doesn't have the temporal density of real production data. Questions with relative time filters ("last month", "last quarter") may return empty results, making it impossible to compare agent behavior.

### Implication

- Remove time filters from live agent testing questions
- Use absolute date ranges that match the data: "for Q3 2025" or just "grouped by loan_type" without time
- The 40 benchmark scenarios should be reviewed: the NPLO scenarios all include time filters ("last month", "last quarter", "Q4 2025") that may not work with the synthetic data

### Status

Open — scenarios may need adjustment for live testing with Fabric Data Agents.

---

## Finding 004: Fabric Data Agents Can Be Created Programmatically

**Date:** 2026-03-25
**Phase:** Phase 6 — Agent Creation

### What Happened

Fabric Data Agents can be created via the REST API using:
```
POST /v1/workspaces/{workspaceId}/items
{
  "displayName": "MyAgent",
  "type": "DataAgent",
  "description": "..."
}
```

The definition structure uses base64-encoded JSON parts:
- `Files/Config/data_agent.json` — schema version envelope
- `Files/Config/draft/stage_config.json` — AI instructions and configuration

AI instructions can be pushed via `updateDefinition` with the `aiInstructions` field.

### What Cannot Be Done via API

- **Data source binding** — connecting the agent to a lakehouse or ontology must be done in the Fabric UI
- **Publishing** — the agent starts in Draft mode; publishing appears to be UI-only
- **Testing/chat** — there is no API to send a question to a Data Agent and get a response

### Implication

The Data Agent can be scaffolded via API (create item + set instructions), but the final configuration (data sources, publish) requires the UI. This is a partial automation story — good enough for CI/CD of the agent definition, but not for fully automated benchmarking.

### Status

Documented. Data source binding via API is a feature gap in Fabric.

---

## Finding 005: Livy API Sessions Fail on F4 Capacity with Schema-Enabled Lakehouse

**Date:** 2026-03-25
**Phase:** Phase 3 — Data Loading

### What Happened

Livy API session creation returns HTTP 202 (accepted) but the session never transitions from 404 to idle. This happens regardless of Spark configuration parameters passed in the request body.

The Spark pool settings on F4 capacity (8 cores / 56 GB) default to requesting 16 cores (4 driver + 4 executor * 1 instance + overhead), which exceeds the F4 limit.

### Root Cause

- F4 capacity has 8 cores / 56 GB
- Default Spark session requests 16 cores / 112 GB
- The session creation is accepted (202) but silently fails on the backend
- No error is returned — the session just stays at 404 forever

### Workaround

Use a **Fabric Notebook** for data loading instead of the Livy API. Notebooks respect the workspace Spark pool settings and environment configuration.

Created `scripts/notebook_load_data.py` with 4 cells that can be pasted into a Fabric Notebook to load all 14 NPLO tables.

### Implication

The Livy API approach (`scripts/02_load_data.py`) works in theory but requires a capacity with enough resources for the default Spark session config, or a way to set Spark pool defaults before creating sessions. The notebook approach is more reliable for small capacities.

### Status

Workaround in place. Livy script retained for larger capacities.

---

## Finding 006: Fabric LLM Discovers Junction Tables Without Ontology

**Date:** 2026-03-25
**Phase:** Phase 7 — Live Agent Testing

### What Happened

Both agents were asked: *"What is the average loan balance per country, based on the borrower's country of residence?"*

This was expected to be a **strong win for the ontology agent** because it requires navigating through `loan_borrower_link` (junction table) — there's no direct FK between `loan` and `borrower`.

**Result:** Both agents returned **identical numbers**. The naked agent discovered the junction table on its own.

### Why This Happened

The Fabric Data Agent uses an LLM (likely GPT-4) that can:
- Inspect the DDL schema and discover FK relationships
- Identify junction tables by pattern (table with two FKs and a role column)
- Generate correct multi-table JOINs from schema inspection alone

### What the Ontology Agent Did Differently

The ontology agent **explained its approach before executing**: "I will recommend the following approach: Use the borrower's country_of_residence to group borrowers..." — this is the guardrail behavior from the AI instructions.

The naked agent just returned numbers without explanation.

### Implication

The LLM-powered Fabric agent is significantly smarter than our rule-based simulated naked agent. The junction table test doesn't differentiate as strongly in practice as predicted in theory.

The ontology's value shifts from **"I know the join path" to "I enforce process"**:
- Governed metric formulas (not just correct SQL, but the *right* formula)
- Explain-before-execute pattern
- Ambiguity detection
- Disallowed interpretation enforcement

The benchmark should focus testing on these governance dimensions rather than basic join discovery.

### Status

Documented. This reframes the ontology value proposition from structural (join paths) to governance (process and correctness).
