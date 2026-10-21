# CUAD EDA and Data Quality Report

## Technical summary

- **Usable for the first GraphRAG prototype:** 509 unique, non-empty contracts were written to a clean JSONL layer with stable IDs.
- **Annotation traceability is measurable:** 13,809 of 13,809 answer spans matched their recorded source offsets exactly (100.00%).
- **Class imbalance is material:** the 41 CUAD clause categories have widely different positive rates, so category-level evaluation is required.
- **Source files remain unchanged:** all cleaning was written to `data/clean/`; the original CUAD JSON files are still the evidence source.

## Dataset scope

| Measure | Value |
|---|---:|
| Declared source version | aok_v1.0 |
| Source contract records | 510 |
| Clean contracts written | 509 |
| Annotation records written | 20,869 |
| Clause categories | 41 |
| Total labelled questions | 20,869 |
| Total answer spans | 13,809 |

The main record grain is one contract. The cleaned annotation grain is one
contract-paragraph-category question, with zero or more evidence spans.

## Contract-length profile

| Measure | Characters | Words |
|---|---:|---:|
| Minimum | 645 | 109 |
| Median | 32,037 | 4,973 |
| 95th percentile | 162,060 | 25,298 |
| Maximum | 300,304 | 47,733 |
| Mean | 50,603 | 7,861 |

Contract sizes vary substantially. Use token-bounded section-aware chunking;
whole-document embedding or extraction would create inconsistent cost and recall.

## Most frequently positive clause categories

| Category | Positive questions | Positive rate | Answer spans |
|---|---:|---:|---:|
| Document Name | 509 | 100.0% | 520 |
| Parties | 508 | 99.8% | 2,550 |
| Agreement Date | 469 | 92.1% | 475 |
| Governing Law | 436 | 85.7% | 463 |
| Expiration Date | 412 | 80.9% | 466 |
| Effective Date | 389 | 76.4% | 446 |
| Anti-Assignment | 374 | 73.5% | 654 |
| Cap On Liability | 275 | 54.0% | 672 |

These categories provide the largest evidence pool for early extraction and
retrieval tests. Frequency should not be interpreted as business importance.

## Sparsest clause categories

| Category | Positive questions | Positive rate |
|---|---:|---:|
| Source Code Escrow | 13 | 2.5% |
| Price Restrictions | 15 | 2.9% |
| Unlimited/All-You-Can-Eat-License | 17 | 3.3% |
| Affiliate License-Licensor | 23 | 4.5% |
| Most Favored Nation | 28 | 5.5% |
| Third Party Beneficiary | 32 | 6.3% |
| No-Solicit Of Customers | 34 | 6.7% |
| Non-Disparagement | 38 | 7.5% |

Sparse categories need stratified evaluation. A single aggregate accuracy score
would be dominated by negative examples and common clause types.

## Integrity issues found during cleaning

| Check | Count |
|---|---:|
| Exact Duplicate Contracts Removed | 1 |

Answer mismatches were not silently repaired. Each cleaned answer retains its
original offset and a `source_evidence_verified` flag so downstream training and
evaluation can filter or review questionable spans.

## Split verification

| Check | Value |
|---|---:|
| Train titles detected | 408 |
| Test titles detected | 102 |
| Train/test title overlap | 0 |
| Main titles absent from both splits | 0 |
| Split titles absent from main dataset | 1 |

Do not construct a new random train/test split until any existing split-title
discrepancies are understood. Contract-level separation is required to avoid
near-identical chunks leaking across evaluation boundaries.

## Clean-output verification

| Verification | Result |
|---|---:|
| Contracts Jsonl Parseable | PASS |
| Annotations Jsonl Parseable | PASS |
| All Contract Ids Unique | PASS |
| All Annotation Document Ids Resolve | PASS |
| All Cleaned Contracts Nonempty | PASS |

## Files produced

- `data/clean/contracts.jsonl` — one normalized contract per line
- `data/clean/annotations.jsonl` — flattened labels and verified evidence spans
- `reports/eda_summary.json` — complete machine-readable profiling results
- `reports/EDA_DATA_QUALITY_REPORT.md` — this report

## Recommended next step

Build chunking against `data/clean/contracts.jsonl`, beginning with ten contracts.
Keep `document_id`, character offsets, and content hashes on every chunk. Create
an evaluation subset stratified across common and sparse clause categories before
calling an LLM or generating embeddings.
