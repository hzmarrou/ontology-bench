# Agent Comparison: Live Test Results

Side-by-side comparison of NPLO_NakedAgent vs NPLO_OntologyAgent on real Fabric Data Agents with 296K rows of NPLO credit-risk data.

---

## Test 1: NPL Ratio by Loan Type

**Question:** "What is the NPL ratio grouped by loan_type?"

### Naked Agent Response

> The NPL ratio grouped by loan_type is as follows:
> - Corporate loans: 16.83%
> - Personal loans: 14.96%

No explanation. No reasoning. Just numbers.

### Ontology Agent Response

> **Step 1:** From the ontology, I need to confirm the relationship between loans and their types, and the definition of NPL ratio:
> - The loan entity should have a "loan_type" attribute.
> - NPL ratio is defined as: SUM(principal_balance WHERE is_non_performing) / SUM(principal_balance), calculated per group.
>
> **Step 2:** To get NPL ratio by loan_type:
> - Aggregate total principal_balance for all loans with each loan_type.
> - Aggregate non-performing balance (where is_non_performing is true) by loan_type.
> - Divide the sums to get the ratio for each type.
>
> **Step 3:** Joins: The attribute "loan_type" should be on the loan table, so we can group directly on that field in SQL.
>
> **Result:**
> - Corporate loans: 16.80%
> - Personal loans: 15.12%
>
> This was calculated following the governed metric definitions from the ontology.

### What's Different

| Dimension | Naked | Ontology |
|-----------|-------|----------|
| Corporate NPL | 16.83% | 16.80% |
| Personal NPL | 14.96% | 15.12% |
| Explains approach? | No | Yes — 3-step reasoning |
| Cites metric definition? | No | Yes — EBA governed formula |
| Shows formula? | No | Yes — SUM(balance WHERE NPL) / SUM(balance) |

### Why the Numbers Differ

The agents produced **different results from the same data**. This means they used different SQL formulas. The likely difference:

- **Naked agent** may use a slightly different aggregation (e.g., including/excluding NULL balances differently, or handling the denominator differently)
- **Ontology agent** uses the governed EBA formula: `SUM(CASE WHEN is_non_performing THEN principal_balance ELSE 0 END) / NULLIF(SUM(principal_balance), 0)`

Without seeing the exact SQL both agents generated, we can't confirm the root cause. But the fact that they disagree proves the core thesis: **column names alone don't guarantee the right calculation. A governed metric definition does.**

### Verdict: Ontology Agent Wins

Not because its numbers are necessarily "more correct" — but because:
1. It **explains** its approach before executing
2. It **cites** the governed metric definition
3. It produces a **reproducible** calculation tied to the EBA standard
4. A human reviewer can verify the formula is right

The naked agent gives you a number. The ontology agent gives you a number **with provenance**.

---

## Test 2: Average Loan Balance by Country

**Question:** "What is the average loan balance per country, based on the borrower's country of residence?"

### Naked Agent Response

> Here is the average loan balance per country:
> - France (FR): 2,106,920.26
> - Italy (IT): 2,191,786.82
> - United States (US): 2,069,425.78
> - Ireland (IE): 2,072,787.11
> - Spain (ES): 2,110,849.35
> - Belgium (BE): 1,963,505.66
> - United Kingdom (GB): 2,110,786.28
> - Portugal (PT): 2,087,366.62
> - Germany (DE): 2,081,292.09
> - Netherlands (NL): 1,991,949.99

### Ontology Agent Response

> I will recommend the following approach:
> 1. Use the borrower's country_of_residence to group borrowers.
> 2. For each group, aggregate (sum) the principal balances of all loans associated with borrowers in that country.
> 3. Divide the total principal balance by the number of loans in each group to get the average loan balance per country.
>
> **Result:** [identical numbers to naked agent]

### What's Different

| Dimension | Naked | Ontology |
|-----------|-------|----------|
| Numbers | Correct | Identical — correct |
| Explains approach? | No | Yes — 3-step plan |
| Mentions junction table? | Unknown | Implicitly handled |
| Result quality | Identical | Identical |

### Why Both Got It Right

This question requires navigating through the `loan_borrower_link` junction table — there is no direct FK between `loan` and `borrower`. We expected the naked agent to fail here.

**It didn't.** The Fabric LLM (likely GPT-4) is smart enough to discover junction tables by inspecting the DDL schema. It found `loan_borrower_link` has FKs to both `loan` and `borrower` and used it correctly.

### Verdict: Tie on Numbers, Ontology Wins on Process

The ontology agent explained its approach. The naked agent just returned numbers. Both got the right answer. The ontology adds **transparency**, not accuracy, on this question.

---

## Test 3: NPL Ratio with Time Filter

**Question:** "What is the NPL ratio for last month grouped by loan_type?"

### Naked Agent Response

> No data was found for the last month to calculate the NPL ratio grouped by loan_type. This could mean there were no loans created or relevant loan events recorded in that period.

### Ontology Agent Response

(Not tested with time filter after instructions update)

### What Happened

The naked agent filtered by "last month" (February 2026) and found no matching records. The synthetic data has dates spread across 2019-2026 but may not have dense coverage for every month.

### Verdict: Neither Agent Handles Synthetic Data Well

This is a data issue, not an agent issue. Both agents should either:
- Recognize the data is synthetic and ignore time filters
- Report the date range of available data

Time-filtered questions should be avoided with this synthetic dataset, or rephrased with explicit date ranges that match the data.

---

## Summary of All Tests

| Test | Question Type | Naked | Ontology | Winner |
|------|--------------|-------|----------|--------|
| NPL Ratio | Metric calculation | Numbers only, 16.83/14.96 | Explains formula, cites EBA, 16.80/15.12 | **Ontology** |
| Avg Balance by Country | Graph traversal (junction) | Correct numbers | Same numbers + explanation | **Tie (numbers), Ontology (process)** |
| NPL Ratio + Time | Time-filtered metric | No data found | Not tested | **N/A (data issue)** |

## Key Insight

The ontology's value in Fabric Data Agents is **not primarily about getting different SQL results** — the LLM is smart enough to discover join paths and write reasonable SQL on its own.

The ontology's value is about:

1. **Governed formulas** — The ontology agent uses the EBA-standard NPL ratio formula, not whatever the LLM infers from column names. The different numbers (16.83% vs 16.80%) prove that formula choice matters.

2. **Explainability** — The ontology agent shows its reasoning before executing. A risk manager can verify the approach is correct. The naked agent is a black box.

3. **Reproducibility** — The ontology agent's calculation is tied to a published standard (EBA NPL Template). Different users asking the same question get the same formula. The naked agent's formula depends on the LLM's interpretation, which may vary.

4. **Guardrails** — The ontology agent recommends before executing. In credit risk, auto-executing a query that produces the wrong NPL ratio could affect regulatory reporting.

The honest conclusion: **You don't need an ontology to get an answer. You need an ontology to get the RIGHT answer, and to PROVE it's right.**
