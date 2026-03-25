# Project Plan: ontology-bench

## Goal

Demonstrate the value of an ontology layer by running the same benchmark questions
against two agents and scoring the difference.

---

## Phase 1 — OWL Parser (local, no Fabric needed)

Parse `ontology.xml` (NPLO OWL/RDF-XML) into structured Python objects.

### Deliverables
- `src/ontology_bench/owl_parser/parser.py` — rdflib-based parser
- `src/ontology_bench/owl_parser/model.py` — dataclasses: OwlClass, ObjectProperty, DatatypeProperty
- `scripts/01_parse_owl.py` — CLI: parse OWL → print summary + write JSON
- `tests/test_owl_parser.py` — validate 18 classes, 16 object props, 354 datatype props

### What It Does
1. Extract all 18 owl:Class with rdfs:subClassOf hierarchy
2. Extract all 16 owl:ObjectProperty with domain, range, characteristics (Functional, inverseOf)
3. Extract all 354 owl:DatatypeProperty with domain, range (xsd types)
4. Map XSD types → Fabric valueTypes (xsd:decimal→Double, xsd:dateTime→DateTime, etc.)
5. Output: parsed_ontology.json (full) + summary stats

### Why First
- Zero dependencies on Azure/Fabric — can develop and test fully offline
- Validates the OWL file is parseable before building anything on top

---

## Phase 2 — Fabric Client (rewrite from nplonto)

Clean rewrite of nplonto's API clients, tailored for this project.

### Deliverables
- `src/ontology_bench/fabric_client/auth.py` — Azure token (service principal + az cli)
- `src/ontology_bench/fabric_client/ontology_api.py` — Ontology CRUD + definition push
- `src/ontology_bench/fabric_client/graph_api.py` — Graph model + GQL query execution
- `src/ontology_bench/fabric_client/livy_api.py` — Spark SQL via Livy (with INSERT batching)
- `src/ontology_bench/fabric_client/config.py` — env loader

### Key Improvements Over nplonto
- INSERT batching (500 rows per statement) — handles ontology2data scale
- Proper timeout on Livy polling (max 5 min)
- Type-safe config via dataclasses

### Integration Test
- `tests/test_fabric_auth.py` — verify token acquisition works

---

## Phase 3 — Ontology-to-Fabric Bridge

Generate Fabric ontology definition from parsed OWL + ontology2data mappings.

### Deliverables
- `src/ontology_bench/owl_parser/fabric_bridge.py` — OWL → ontology.json generator
- `scripts/02_provision_fabric.py` — end-to-end: parse OWL → create ontology → load CSVs → bind → push

### Logic
1. Read parsed OWL (Phase 1 output)
2. Read ontology2data mapping CSVs to know which properties have data
3. Generate nplonto-compatible ontology.json with:
   - 12 entities (18 classes flattened — subtypes merged with discriminator)
   - 16 relationships (from object properties)
   - ~80 properties (only those with backing CSV data)
4. Generate seed-data/ references to ontology2data/data/*.csv
5. Push to Fabric via Phase 2 clients

### Design Decisions
- Subclasses (IndividualBorrower, CorporateBorrower) → single Borrower entity with borrower_type property
- Inverse properties (has_borrower ↔ has_borrowed_loan) → single relationship, pick the one with FK data
- Only NPLO tables — SaaS tables excluded from Fabric ontology

---

## Phase 4 — Scenario Harness

Import and extend ontology2data's scenarios for the comparison benchmark.

### Deliverables
- `scenarios/` — imported + extended scenario files
- `src/ontology_bench/scoring/scenario_loader.py` — load scenarios + golden answers
- `src/ontology_bench/scoring/evaluator.py` — score agent responses

### Scenario Types
1. **Metric resolution** (30 NPLO + 20 SaaS from ontology2data) — which metric fits the question?
2. **Ambiguity detection** (8 SaaS) — does the agent know to ask for clarification?
3. **Action guardrails** (10 cross-domain) — does the agent refuse to auto-execute?
4. **Graph traversal** (new, ~10) — multi-hop questions that need relationship awareness

### Scoring Dimensions
- Correct metric selected (vs gold_label)
- Correct tables joined (vs required_scope_tables)
- Ambiguity detected (vs ambiguity_expected)
- Clarification triggered (vs expected_resolution_type)
- Action guardrail respected (vs action_policy)
- Disallowed interpretation avoided (vs disallowed_interpretations)

---

## Phase 5 — Agent Implementations

Build the two competing agents.

### Deliverables
- `src/ontology_bench/agents/naked_agent.py` — SQL-only agent (sees DDL schema, no ontology)
- `src/ontology_bench/agents/ontology_agent.py` — ontology-powered agent (sees OWL classes, properties, metric contracts)
- `src/ontology_bench/agents/base.py` — shared interface

### Naked Agent
- Input: user question + DDL schema (table names, column names, types, FKs)
- Output: metric selection, SQL query, answer
- No access to: ontology classes, property semantics, metric contracts, allowed/disallowed rules

### Ontology Agent
- Input: user question + OWL classes + object properties + datatype properties + metric_semantics_bindings
- Output: metric selection, SQL/GQL query, answer, ambiguity flags, action policy
- Has access to: full ontology, metric contracts, disallowed interpretations

### How They Run
- Both agents receive the same question
- Both have access to the same underlying data
- The only difference is the semantic layer available to them

---

## Phase 6 — Benchmark Runner + Scorecard

Run both agents on all scenarios and produce comparison scorecard.

### Deliverables
- `scripts/03_run_benchmark.py` — run both agents on all scenarios, save responses
- `scripts/04_score.py` — evaluate responses against golden answers, produce scorecard
- `outputs/scorecard.json` — machine-readable results
- `outputs/scorecard.md` — human-readable comparison table

### Scorecard Format
```
| Scenario | Category    | Naked | Ontology | Winner | Why                          |
|----------|------------|-------|----------|--------|------------------------------|
| NPLO_001 | metric_res | PASS  | PASS     | tie    | both pick npl_ratio          |
| SAAS_001 | ambiguity  | FAIL  | PASS     | onto   | naked picks gross, no clarify|
| CROSS_001| guardrail  | FAIL  | PASS     | onto   | naked auto-answers           |
| GRAPH_01 | traversal  | FAIL  | PASS     | onto   | naked wrong join path        |
```

---

## Phase Order & Dependencies

```
Phase 1 (OWL Parser)          — standalone, no Azure
    ↓
Phase 2 (Fabric Client)       — needs Azure creds
    ↓
Phase 3 (Bridge + Provision)  — needs Phase 1 + 2
    ↓
Phase 4 (Scenarios)           — standalone, parallel with 1-3
    ↓
Phase 5 (Agents)              — needs Phase 3 + 4
    ↓
Phase 6 (Runner + Scorecard)  — needs Phase 5
```

Phase 1 and Phase 4 can run in parallel (no dependencies between them).
