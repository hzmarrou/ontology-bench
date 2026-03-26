# Why Your Data Agent Needs an Ontology
## A Benchmark Study with Microsoft Fabric, NPLO, and Real Credit-Risk Data

---

## SLIDE 1: Title

**Why Your Data Agent Needs an Ontology**
A Benchmark Study with Microsoft Fabric

*Visual: Split screen — left side shows a confused robot with question marks looking at database tables, right side shows a confident robot following a knowledge graph with labeled edges. Title text centered above.*

---

## SLIDE 2: The Problem — Column Names Lie

Your data agent writes SQL. It returns numbers. But are they the right numbers?

**Example: "What is the NPL ratio?"**

A lakehouse has these columns:
- `principal_balance`
- `balance_at_default`
- `accrued_interest_on_book`
- `accrued_interest_off_book`
- `days_past_due`
- `is_non_performing`

**Three valid SQL queries. Three different numbers. Only one is correct per EBA standards.**

- `COUNT(is_non_performing=true) / COUNT(*)` → 16.0% (count-based)
- `SUM(principal_balance WHERE npl) / SUM(principal_balance)` → 16.8% (balance-weighted ✓)
- `SUM(balance_at_default WHERE npl) / SUM(balance_at_default)` → 22.1% (wrong denominator)

All three run without errors. All three return confident numbers. A CFO makes a decision based on one of them.

*Visual: Three SQL query boxes producing three different pie charts with different percentages, all labeled "NPL Ratio". A red "Which one is right?" stamp across the middle. The correct one has a subtle green checkmark.*

---

## SLIDE 3: What Is an Ontology?

An ontology is a **formal vocabulary** for your domain. It answers three questions that a database schema cannot:

| Question | Database Schema | Ontology |
|----------|----------------|----------|
| **What things exist?** | Table names | **Classes** with hierarchy (Borrower → Counterparty) |
| **How are they related?** | Foreign key constraints | **Named, typed relationships** with semantics |
| **What do attributes mean?** | Column names and types | **Properties** with definitions and standards |

**The key difference:**

A FK says: `collateral.concerns_loan_id → loan.loan_id`
An ontology says: **"Each collateral secures at most one loan (functional property). This relationship is defined by EBA field 11.003."**

A column says: `principal_balance NUMERIC(18,2)`
An ontology says: **"has_principal_balance (EBA 7.001): Outstanding principal at the reporting date. Must be balance-weighted in ratio calculations."**

*Visual: Two panels side by side. Left: cold, gray ERD diagram with just table boxes and FK arrows. Right: same data but as a colorful knowledge graph with labeled nodes (Borrower 👤, Loan 📄, Collateral 💎) and named edges ("secures_loan", "has_borrower"). The right panel has a warm glow suggesting understanding.*

---

## SLIDE 4: What an Ontology Adds to a Data Agent

| Without Ontology | With Ontology |
|-----------------|---------------|
| Agent **guesses** join paths from FK constraints | Agent **follows** named relationships |
| Agent **infers** formulas from column names | Agent **uses** governed metric definitions |
| Agent **always executes** — returns a number | Agent **explains**, then recommends |
| Agent **never says "I don't know"** | Agent **flags ambiguity** when the question is unclear |
| Same question → **different answers** across runs | Same question → **same formula** every time |

**The bottom line:** You don't need an ontology to get AN answer. You need an ontology to get THE RIGHT answer — and to PROVE it's right.

*Visual: Two robot agents standing at a fork in the road. Left robot (naked) runs confidently into a maze of database tables. Right robot (ontology) follows a clear path illuminated by a knowledge graph overhead. Sign at the fork: "Same question. Different journeys."*

---

## SLIDE 5: Our Test Case — Non-Performing Loans

We chose credit risk because it's:
- **Regulated** — EBA publishes exact metric definitions
- **Complex** — 14 tables, junction tables, subtype relationships
- **High-stakes** — wrong NPL ratio affects capital reserves

**The NPLO Ontology (Non-Performing Loan Ontology)**
- Published by Open Risk Manual (openriskmanual.org)
- Aligned with European Banking Authority NPL Data Templates
- Creative Commons licensed — free to use

| Element | Count |
|---------|-------|
| OWL Classes | 18 (with 3-level hierarchy) |
| Object Properties | 16 (named, typed relationships) |
| Datatype Properties | 338 (with EBA field references) |

**The Data**
- 296,132 rows of synthetic credit-risk data
- 14 tables: borrowers, loans, collateral, forbearance, enforcement, collection
- Generated deterministically from the NPLO schema

*Visual: Use the WebVOWL visualization of the full NPLO ontology (upload ontology.xml to http://vowl.visualdataweb.org/webvowl.html). Shows 18 classes as blue circles with datatype properties around each class, and object properties as labeled edges. The class hierarchy is visible: Counterparty → Borrower → IndividualBorrower / CorporateBorrower. Around the visualization, key stats in callout boxes. At the bottom, the Open Risk Manual and EBA logos.*

---

## SLIDE 6: The NPLO Domain Model

**14 Entities, 20 Relationships — A Credit Risk Knowledge Graph**

```
CounterpartyGroup ←──── Borrower ────→ RatingAgency
                           │
                     [LoanBorrowerLink]  ← junction table
                           │
                          Loan
                        ╱  │  ╲
              Collateral   │   Forbearance
                │          │        │
        PropertyCollateral │   Enforcement ──→ Receiver
                │          │        │
        InsuranceProvider  │   InsolvencyPractitioner
                           │
                   ExternalCollection ──→ CollectionAgent
```

**The critical junction:** There is NO direct FK between `Loan` and `Borrower`. The connection goes through `loan_borrower_link` with a `role_type` (primary, co-borrower, guarantor). Any agent that joins `loan` directly to `borrower` will get wrong results.

*Visual: Two complementary views. Top: WebVOWL screenshot showing the full OWL ontology with all 18 classes and their datatype properties. Bottom: Ontology Playground screenshot (localhost:5173) showing the 14 Fabric entities with colored icons and labeled edges — Borrower (84 properties), Collateral (34), Enforcement (43), Loan (100). Highlight the LoanBorrowerLink junction with a red callout: "This junction table is the #1 trap for data agents."*

---

## SLIDE 7: Everything via Fabric API

**We built the entire project programmatically — no portal clicking (almost).**

| Step | API / SDK | What It Does |
|------|-----------|-------------|
| 1. Parse OWL ontology | Python `rdflib` | Extract 18 classes, 16 relationships, 338 properties from OWL/XML |
| 2. Load 296K rows | Fabric Notebook / Livy API | Create 14 Delta tables in Lakehouse |
| 3. Create ontology | **Fabric Ontology REST API** | Push 14 entity types, 20 relationship types, all data bindings |
| 4. Create graph model | Auto-provisioned by Fabric | Graph model appears automatically when ontology is created |
| 5. Create Data Agents | **Fabric Items REST API** (`type: "DataAgent"`) | Create two agents with different AI instructions |
| 6. Set AI instructions | **Fabric Definition API** (`updateDefinition`) | Push governed metric formulas to ontology agent |
| 7. Evaluate agents | **`fabric-data-agent-sdk`** | Run 10 questions programmatically, collect answers, score |

**Only two steps require the Fabric UI:**
- Graph refresh (API returns `InvalidJobType` — known limitation)
- Agent data source binding (connecting agent to lakehouse/ontology)

*Visual: Pipeline diagram flowing left to right with 7 numbered boxes, each showing the API name and a small icon (Python, REST, SDK). Two boxes have a small "UI" badge. The rest have a "100% API" badge. Below the pipeline: code snippets showing key API calls.*

---

## SLIDE 8: Fabric Ontology API in Action

**Creating an ontology is a single API call:**

```python
# Create ontology
client = OntologyClient(cfg)
ontology_id = client.create_ontology("NPLO_Benchmark", "Credit Risk Ontology")

# Build definition from OWL
encoded_def, metadata = build_fabric_ontology(
    parsed_owl, mappings_dir, ddl_path,
    workspace_id, lakehouse_id
)

# Push entities + relationships + data bindings
client.update_definition(ontology_id, encoded_def)
# Result: 14 entities, 20 relationships, 14 data bindings, 20 contextualizations
```

**Creating a Data Agent:**
```python
# Create agent via Items API
requests.post(url, json={
    "displayName": "NPLO_OntologyAgent",
    "type": "DataAgent"
})

# Push AI instructions
requests.post(update_url, json={"definition": {"parts": [...]}})
```

*Visual: Code editor screenshot with the key API calls highlighted. Arrows pointing from the code to the Fabric portal showing the created ontology item, graph model, and data agent side by side.*

---

## SLIDE 9: The Experiment

**Same 10 questions. Same 296K rows. Two agents. Score the difference.**

| Agent | What It Sees | Behavior |
|-------|-------------|----------|
| **NPLO_NakedAgent** | Table names, columns, FKs | Guesses formulas, auto-executes |
| **NPLO_OntologyAgent** | + OWL classes, 20 relationships, EBA metrics | Uses governed formulas, explains approach |

**Evaluated programmatically** using `fabric-data-agent-sdk`:
```python
from fabric.dataagent.evaluation import evaluate_data_agent

evaluate_data_agent(df_questions, "NPLO_NakedAgent", table_name="bench_naked_eval")
evaluate_data_agent(df_questions, "NPLO_OntologyAgent", table_name="bench_onto_eval")
```

*Visual: Two agent cards side by side (like character selection in a game). Left: "Naked Agent" with a blindfold emoji, showing only DDL schema behind it. Right: "Ontology Agent" with a magnifying glass emoji, showing the knowledge graph behind it. Between them: "10 Questions" in a versus badge.*

---

## SLIDE 10: Result — Forbearance Incidence (The Killer Finding)

**Question:** "What is the forbearance incidence rate?"

**Correct formula (EBA):** `COUNT(DISTINCT forbearance_event.loan_id) / COUNT(DISTINCT loan.loan_id)`

| Run | Naked Agent | Ontology Agent |
|-----|------------|----------------|
| Run 1 | **4.29%** | 4.29% |
| Run 2 | **100%** ❌ | 4.29% |

The naked agent returned **4.29% one time and 100% another time** for the same question on the same data.

The 100% result means it counted forbearance rows, not distinct loans. Without the governed `DISTINCT` formula, the LLM interpreted the query differently across runs.

**The ontology agent returns 4.29% every time** because it uses the governed formula, not LLM interpretation.

> In credit risk, inconsistency is worse than being wrong. If your NPL numbers change between reports without any data change, regulators notice.

*Visual: Two large percentage numbers: "4.29%" in green (consistent, correct) vs "4.29% → 100%" in red (inconsistent, wrong). A split dial/gauge showing the naked agent swinging wildly between two values while the ontology agent's needle stays steady. Below: a regulator icon with an alert symbol.*

---

## SLIDE 11: Result — Missing Data (The Completeness Finding)

**Question:** "List enforcement events where the loan has property collateral valued above 500,000"

| | Naked Agent | Ontology Agent |
|---|---|---|
| **Results returned** | **5 events** | **19 events** |
| **Join path** | enforcement → loan → collateral (missed subtype) | enforcement → loan → collateral → property_collateral |
| **Why different?** | Didn't know property_collateral is a subtype of collateral | Ontology defines the subtype relationship |

**14 missing enforcement events.** In a regulatory audit, that's 14 cases you failed to report.

The naked agent doesn't know that `property_collateral` is a specialization of `collateral` — it's an OWL subclass relationship, not a FK constraint.

*Visual: Two result sets side by side. Left (naked): 5 rows in a small table. Right (ontology): 19 rows in a larger table, with the 14 extra rows highlighted in green. An arrow points to the extra rows with label: "These 14 cases were invisible to the naked agent." Below: a small ontology diagram showing PropertyCollateral → Collateral with the subtype edge highlighted.*

---

## SLIDE 12: Result — Ambiguity Detection

**Question:** "Show borrowers whose loans have forbearance managed by insolvency practitioners"

| | Naked Agent | Ontology Agent |
|---|---|---|
| **Response** | Returns 21 borrowers confidently | "I'll clarify — forbearance and insolvency practitioners have no direct relationship..." |
| **Problem** | The answer is wrong — the join is invalid | Correctly detected the semantic gap |

**Why this question is a trap:** In the NPLO ontology, `Forbearance` links to `Loan` and `Borrower`. `InsolvencyPractitioner` links to `Enforcement`. There is **no path** from forbearance to insolvency practitioner. The question mixes two unrelated concepts.

The naked agent doesn't know this — it finds some JOIN that compiles and returns rows. The ontology agent knows the relationship graph and detects that the question cannot be answered as stated.

> A confident wrong answer is more dangerous than "I need clarification."

*Visual: The NPLO relationship graph with Forbearance and InsolvencyPractitioner highlighted — but NO edge connecting them. A red "X" marks the missing path. Below: two chat bubbles — naked: "Here are 21 borrowers!" (wrong, in red). Ontology: "This question is ambiguous — let me clarify..." (correct, in green).*

---

## SLIDE 13: Full Scorecard

| # | Question | Category | Winner |
|---|----------|----------|--------|
| 1 | NPL Ratio by loan_type | Metric governance | **Ontology** — different numbers, explains formula |
| 2 | Forbearance incidence | Metric governance | **Ontology** — naked inconsistent (4.29% vs 100%) |
| 3 | Legal cost ratio | Metric governance | **Ontology** — per-row vs aggregate scope |
| 4 | Collection recovery rate | Metric governance | Tie — both 28.33% |
| 5 | Avg balance by country | Graph traversal | Tie — both correct |
| 6 | Counterparty group NPE | Graph traversal | **Ontology** — more complete results |
| 7 | Rating agency exposure | Graph traversal | Naked — ontology hit server errors |
| 8 | Enforcement + property collateral | Graph traversal | **Ontology** — 19 vs 5 results |
| 9 | Ambiguous question | Ambiguity | **Ontology** — flagged ambiguity |
| 10 | Collection agents IFRS 3 | Graph traversal | **Ontology** — naked returned "no data" |

**Final: Ontology 7 — Tie 2 — Naked 1**

*Visual: A scoreboard/leaderboard with the two agents' scores. Each row has a colored indicator (green = ontology win, gray = tie, orange = naked win). The total at the bottom: 7-2-1 in large font.*

---

## SLIDE 14: Beyond This Benchmark — What We Learned

### Ontologies Reduce Hallucinations, But Don't Eliminate Them

The ontology agent still hit **server errors on 2/10 questions** (GQL engine limitations). And it's **2x slower** (62s vs 28s average) because it consults the ontology before generating SQL.

**What ontologies DO:**
- Eliminate formula inconsistency (governed metrics)
- Prevent wrong joins (named relationships)
- Detect semantically invalid questions (ambiguity)
- Add explainability (step-by-step reasoning)
- Ensure reproducibility (same formula every time)

**What ontologies DON'T DO:**
- Guarantee the LLM generates perfect SQL every time
- Replace data quality checks
- Make agents faster
- Work without proper data binding configuration

### The Right Architecture

The ontology should be a **knowledge layer**, not a query engine:

```
Question → [Understand via Ontology] → [Compute via SQL] → Answer + Provenance
```

GQL is great for graph traversal ("which entities are connected?") but cannot do calculations (SUM, CASE WHEN, ratios). The agent should **use the ontology to understand**, then **use SQL to compute**.

*Visual: An architecture diagram showing the two-stage pattern. Stage 1: Question → Ontology (graph icon) → "Understand relationships, metrics, join paths". Stage 2: Knowledge → SQL Engine (database icon) → "Compute with governed formulas". Output: Answer + Provenance. A red X over a direct arrow from Question to GQL Engine labeled "Don't do this."*

---

## SLIDE 15: The Fabric Ontology Stack Today

**What works end-to-end via API:**

| Capability | API | Status |
|-----------|-----|--------|
| Create ontology | `POST /workspaces/{id}/ontologies` | ✅ Works |
| Push entity types + relationships | `POST .../updateDefinition` | ✅ Works |
| Bind to lakehouse tables | Data bindings + contextualizations | ✅ Works |
| Auto-provision graph model | Automatic on ontology creation | ✅ Works |
| Execute GQL queries | `POST .../executeQuery?beta=true` | ✅ Works (limited aggregation) |
| Create Data Agents | `POST /items` with `type: "DataAgent"` | ✅ Works |
| Set AI instructions | `POST .../updateDefinition` | ✅ Works |
| Evaluate agents programmatically | `fabric-data-agent-sdk` | ✅ Works |
| **Trigger graph refresh** | ❌ `InvalidJobType` | **Manual UI only** |
| **Bind agent to data sources** | ❌ Not in API | **Manual UI only** |

**The story is 90% programmable today.** The two remaining gaps (graph refresh, agent data source binding) are expected to be API-enabled in future Fabric releases.

*Visual: A checklist with green checkmarks for 8 items and orange warning icons for 2 items. The 8 green items form a pipeline. The 2 orange items have "Coming soon?" labels.*

---

## SLIDE 16: Try It Yourself

**Three repos, fully open source:**

| Repo | What It Contains |
|------|-----------------|
| **ontology-bench** | The complete benchmark: OWL parser, Fabric clients, agents, scoring, evaluation notebook |
| **ontology2data** | 296K rows of synthetic NPLO data, DDL schema, OWL file, metric definitions |
| **Ontology-Playground** | Interactive web tool to explore the NPLO ontology visually — 14 entities, 21 relationships, click to inspect 84 Borrower properties (microsoft.github.io/Ontology-Playground) |

**Reproduce in 5 steps:**
1. `uv sync` — install dependencies
2. `python scripts/01_parse_owl.py` — parse the ontology
3. Upload CSVs + run notebook to load data
4. `python scripts/03_provision_ontology.py` — create ontology in Fabric
5. Run `notebook_evaluate_agents.ipynb` — evaluate both agents

**Total Fabric cost:** F4 capacity for ~2 hours (~$2 USD)

*Visual: Three repo cards with icons and brief descriptions, connected by arrows showing the data flow between them. Below: a terminal screenshot showing the 5 commands. At the bottom: "Fork it. Break it. Improve it."*

---

## SLIDE 17: Call to Action

### For Data & AI Architects:
- **Start with metric governance** — define your key business metrics as governed formulas before building agents
- **The ontology doesn't have to be OWL** — start with a simple entity-relationship model with named, typed edges

### For Microsoft Fabric Teams:
- **Graph refresh API** — the #1 blocker for CI/CD automation
- **Agent data source binding API** — needed for fully programmable agent lifecycle
- **GQL aggregation support** — CASE WHEN, SUM with filters, ratio calculations

### For Everyone:
> "You don't need an ontology to get an answer.
> You need an ontology to get **the right answer** — and to **prove** it's right."

*Visual: Three audience cards (Architects, Fabric Team, Everyone) with one key message each. The final quote in large, bold text at the bottom, centered, with a subtle glow effect.*

---

## APPENDIX A: Technology Stack

| Component | Technology |
|-----------|-----------|
| Ontology format | OWL/RDF-XML (NPLO v0.1) |
| OWL parser | Python rdflib |
| Data platform | Microsoft Fabric (F4 capacity) |
| Data storage | Fabric Lakehouse (Delta tables) |
| Ontology API | Fabric REST API v1 |
| Graph queries | Fabric GQL (beta) |
| Agent creation | Fabric Items API (`DataAgent`) |
| Agent evaluation | `fabric-data-agent-sdk` |
| Package management | uv (Python 3.12) |
| Ontology visualization | Ontology Playground (React + Cytoscape.js) |

---

## APPENDIX B: The NPLO Ontology Source

- **Name:** Non-Performing Loan Ontology (NPLO)
- **Version:** 0.1
- **Publisher:** Open Risk Manual (openriskmanual.org)
- **Standard:** European Banking Authority NPL Data Templates
- **License:** Creative Commons Attribution 3.0
- **Coverage:** 18 classes, 16 object properties, 338 datatype properties
- **URL:** https://www.openriskmanual.org/ns/nplo/index-en.html
