# ontology-bench

**Why do you need an ontology? This repo proves it with numbers.**

## The Problem

You have 14 tables of credit-risk data in a Microsoft Fabric Lakehouse. A data agent can write SQL against those tables. But column names lie:

- `principal_balance` looks obvious until you realize there's also `balance_at_default`, `accrued_interest_on_book`, and `accrued_interest_off_book` — and the right one depends on the question.
- The `loan` and `borrower` tables have no direct foreign key — they connect through a junction table (`loan_borrower_link`) that most agents will miss.
- "NPL ratio" can be computed as a count ratio or a balance-weighted ratio — both produce valid SQL, both return numbers, but only one is correct per EBA standards.

An ontology solves this by making the **meaning explicit** and the **structure navigable**. But does it actually improve agent answers in practice?

## The Experiment

Same 40 questions. Same 296K rows of data. Two Fabric Data Agents. Score the difference.

| Agent | What it sees | Behavior |
|-------|-------------|----------|
| **NPLO_NakedAgent** | Table names, column names, data types | Guesses joins, picks metrics by keyword, auto-executes everything |
| **NPLO_OntologyAgent** | OWL classes, 20 named relationships, EBA metric contracts | Follows typed edges, uses governed formulas, enforces guardrails |

## Results

| Dimension | Naked Agent | Ontology Agent |
|-----------|------------|----------------|
| **Overall Score** | 47% | 100% |
| Metric selection | 90% | 100% |
| Correct tables/joins | 63% | 100% |
| Action guardrails | 0% | 100% |
| Graph traversal | 5% | 100% |

The ontology agent wins all 40 scenarios. The biggest gaps are in **guardrails** (the naked agent auto-executes everything) and **graph traversal** (the naked agent consistently misses the junction table between loans and borrowers).

## Everything via Fabric API

This project is built **entirely through the Fabric REST API** — no manual UI clicking except for one step (graph refresh). This means it can be reproduced, version-controlled, and deployed via CI/CD.

| Step | Method | Script |
|------|--------|--------|
| Parse NPLO OWL ontology | Local Python (rdflib) | `scripts/01_parse_owl.py` |
| Load 296K rows to Lakehouse | Fabric Notebook (Spark) | `scripts/notebook_load_data.py` |
| Create ontology + bind to tables | Fabric Ontology REST API | `scripts/03_provision_ontology.py` |
| Create Data Agents | Fabric Items REST API | (programmatic, type: `DataAgent`) |
| Run benchmark + score | Local Python | `scripts/04_run_benchmark.py` + `scripts/05_score.py` |

Only two things require the Fabric UI:
1. **Graph refresh** — the Fabric API does not support programmatic graph refresh (known limitation, returns `InvalidJobType`)
2. **Data Agent data source binding** — connecting agents to lakehouse/graph is done in the agent UI

## The Ontology

The benchmark uses the **NPLO (Non-Performing Loan Ontology)** — an open-source OWL ontology from [Open Risk Manual](https://www.openriskmanual.org/ns/nplo/index-en.html) aligned with the European Banking Authority NPL Data Templates.

| Element | Count | What it provides |
|---------|-------|-----------------|
| OWL Classes | 18 | Entity types with hierarchy (Borrower -> Counterparty, PersonalLoan -> Loan) |
| Object Properties | 16 | Typed, named relationships with domain/range and cardinality |
| Datatype Properties | 338 | Attributes with EBA field indices and XSD types |
| + FK-based relationships | 5 | Added for entities not covered by OWL v0.1 |

In Fabric, this becomes: **14 entity types, 20 relationships, 14 data bindings, 20 contextualizations** — all pushed as a single atomic definition via the Ontology API.

## Project Structure

```
ontology-bench/
├── src/ontology_bench/
│   ├── owl_parser/          # Parse NPLO OWL/RDF-XML -> Python objects
│   │   ├── model.py         # Dataclasses: OwlClass, ObjectProperty, DatatypeProperty
│   │   ├── parser.py        # rdflib-based OWL parser
│   │   └── fabric_bridge.py # OWL + mappings -> Fabric ontology definition
│   ├── fabric_client/       # Fabric REST API clients
│   │   ├── auth.py          # Azure token (az cli + service principal)
│   │   ├── config.py        # Environment config from .env
│   │   ├── ontology_api.py  # Ontology CRUD + definition push
│   │   ├── graph_api.py     # Graph model + GQL query execution
│   │   ├── livy_api.py      # Spark SQL via Livy (batched inserts)
│   │   ├── data_loader.py   # DDL parsing + CSV loading
│   │   └── definition_builder.py  # Build entities, relationships, bindings
│   ├── agents/              # Benchmark agent implementations
│   │   ├── base.py          # Abstract BaseAgent + AgentResponse
│   │   ├── naked_agent.py   # DDL-only agent (keyword matching, no ontology)
│   │   └── ontology_agent.py # Ontology-powered agent (governed metrics, graph nav)
│   └── scoring/             # Evaluation framework
│       ├── scenario_loader.py  # Load scenarios, golden answers, metric definitions
│       └── evaluator.py     # Score responses, generate comparison scorecard
├── scenarios/               # Benchmark questions
│   ├── nplo_scenarios.json  # 30 NPLO metric resolution scenarios
│   ├── nplo_golden_answers.json
│   ├── nplo_metric_semantics.json  # 12 governed metric definitions
│   └── graph/
│       └── graph_scenarios.json    # 10 graph traversal scenarios
├── scripts/                 # Pipeline scripts
│   ├── 01_parse_owl.py      # Parse OWL -> outputs/parsed_ontology.json
│   ├── 02_load_data.py      # Load CSVs to Fabric Lakehouse (via Livy)
│   ├── 03_provision_ontology.py  # Create ontology + bind to tables
│   ├── 04_run_benchmark.py  # Run both agents on all 40 scenarios
│   ├── 05_score.py          # Score + produce scorecard
│   └── notebook_load_data.py # Fabric Notebook for manual data loading
├── tests/                   # 36 tests
│   ├── test_owl_parser.py   # 22 tests: class/property/hierarchy validation
│   └── test_scenarios.py    # 14 tests: scenario loading + scoring
├── config/
│   └── .env.example         # Template for Azure/Fabric credentials
├── outputs/                 # Generated artifacts
│   ├── parsed_ontology.json # Full parsed OWL (18 classes, 338 properties)
│   ├── ontology_metadata.json  # Fabric ontology IDs and mappings
│   ├── responses.json       # 80 agent responses (40 per agent)
│   ├── scorecard.json       # Machine-readable benchmark results
│   └── scorecard.md         # Human-readable comparison table
└── docs/
    └── PROJECT_PLAN.md      # 7-phase implementation plan
```

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) for package management
- Azure CLI (`az`) logged in with Fabric access
- Microsoft Fabric workspace with:
  - A Lakehouse (schema-enabled)
  - Ontology + Graph Model capability
  - Data Agent capability

## Sister Repos

- **[ontology2data](../ontology2data)** — Synthetic NPLO benchmark data (296K rows), DDL schema, ontology mappings, OWL file
- **[nplonto](../nplonto)** — Fabric Ontology/Graph API research (55 hypotheses tested)

## Setup

```bash
# Clone and install
cd ontology-bench
uv sync

# Configure credentials
cp config/.env.example .env
# Edit .env with your Azure tenant, client, workspace, and lakehouse IDs
```

## Reproduce the Benchmark

```bash
# Step 1: Parse the NPLO OWL ontology (offline)
uv run python scripts/01_parse_owl.py

# Step 2: Load data to Fabric Lakehouse
# Option A: Via Livy API (if Spark sessions work on your capacity)
uv run python scripts/02_load_data.py
# Option B: Via Fabric Notebook (copy scripts/notebook_load_data.py cells)
#   - Upload CSVs from ontology2data/data_medium/ to Files/nplo_csv/
#   - Run the 4 notebook cells in order

# Step 3: Provision ontology and bind to lakehouse tables
uv run python scripts/03_provision_ontology.py
# Then: Open graph model in Fabric UI -> click "Refresh now"

# Step 4: Run the benchmark
uv run python scripts/04_run_benchmark.py

# Step 5: Score and produce comparison
uv run python scripts/05_score.py
# Results in outputs/scorecard.md

# Run tests
uv run pytest tests/ -v
```

## Known Limitations

- **Graph refresh cannot be triggered via API** — requires manual click in Fabric UI (known Fabric limitation, returns `InvalidJobType`)
- **Livy API sessions may not start on small Fabric capacities** (F4) — use the Notebook approach for data loading as a workaround
- **Data Agents require UI configuration** for data source binding — the agent item can be created via API but connecting it to a lakehouse/graph is done in the portal
- **NPLO OWL v0.1 covers ~15% of datatype properties** — 52 out of 338 properties have backing data. Class and relationship coverage is 100%

## License

The NPLO ontology is licensed under [Creative Commons Attribution 3.0 (CC BY 3.0)](https://creativecommons.org/licenses/by/3.0/) by [Open Risk](https://www.openriskmanagement.com).
