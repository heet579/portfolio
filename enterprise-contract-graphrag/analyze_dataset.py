"""Profile, clean, and verify CUAD without modifying the source files."""

from __future__ import annotations

import hashlib
import json
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parent
SOURCE = ROOT / "data" / "CUADv1.json"
TRAIN = ROOT / "data" / "train_separate_questions.json"
TEST = ROOT / "data" / "test.json"
CLEAN_DIR = ROOT / "data" / "clean"
REPORT_DIR = ROOT / "reports"


def clean_text(value: str) -> str:
    """Normalize Unicode and whitespace without changing legal wording."""
    value = unicodedata.normalize("NFKC", value).replace("\ufeff", "")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"[ \t\f\v]+", " ", value)
    value = re.sub(r" *\n *", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def stable_document_id(text: str) -> str:
    return f"contract_{hashlib.sha256(text.encode()).hexdigest()[:12]}"


def percentile(values: list[int], fraction: float) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    index = round((len(ordered) - 1) * fraction)
    return ordered[index]


def category_from_qa(qa: dict[str, Any]) -> str:
    identifier = str(qa.get("id", ""))
    return identifier.rsplit("__", 1)[-1] if "__" in identifier else "Unknown"


def titles_from_split(path: Path) -> set[str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    records = payload.get("data", []) if isinstance(payload, dict) else payload
    if not isinstance(records, list):
        return set()
    return {
        clean_text(str(record.get("title", ""))).casefold()
        for record in records
        if isinstance(record, dict) and record.get("title")
    }


def main() -> None:
    payload = json.loads(SOURCE.read_text(encoding="utf-8"))
    source_records = payload.get("data", [])
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    lengths: list[int] = []
    word_counts: list[int] = []
    paragraphs_per_contract: list[int] = []
    category_total: Counter[str] = Counter()
    category_positive: Counter[str] = Counter()
    answer_count_by_category: Counter[str] = Counter()
    title_counts: Counter[str] = Counter()
    content_hash_titles: defaultdict[str, list[str]] = defaultdict(list)
    issue_counts: Counter[str] = Counter()
    issue_examples: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    cleaned_contracts: list[dict[str, Any]] = []
    cleaned_annotations: list[dict[str, Any]] = []
    seen_document_ids: set[str] = set()
    seen_content_hashes: set[str] = set()
    verified_answers = 0
    total_answers = 0

    for source_index, record in enumerate(source_records, start=1):
        raw_title = str(record.get("title", ""))
        title = clean_text(raw_title)
        paragraphs = record.get("paragraphs", [])
        raw_contexts = [str(p.get("context", "")) for p in paragraphs if isinstance(p, dict)]
        cleaned_contexts = [clean_text(context) for context in raw_contexts if clean_text(context)]
        cleaned_text = "\n\n".join(cleaned_contexts)

        if not title:
            issue_counts["blank_titles"] += 1
        if not cleaned_text:
            issue_counts["empty_contract_text"] += 1

        content_hash = hashlib.sha256(cleaned_text.encode()).hexdigest()
        document_id = stable_document_id(cleaned_text)
        title_counts[title.casefold()] += 1
        content_hash_titles[content_hash].append(title)
        lengths.append(len(cleaned_text))
        word_counts.append(len(cleaned_text.split()))
        paragraphs_per_contract.append(len(cleaned_contexts))

        if content_hash in seen_content_hashes:
            issue_counts["exact_duplicate_contracts_removed"] += 1
            if len(issue_examples["exact_duplicate_contracts_removed"]) < 10:
                issue_examples["exact_duplicate_contracts_removed"].append(
                    {"title": title, "content_hash": content_hash}
                )
            continue
        seen_content_hashes.add(content_hash)
        if document_id in seen_document_ids:
            raise RuntimeError(f"document ID collision: {document_id}")
        seen_document_ids.add(document_id)

        contract_categories: set[str] = set()
        annotation_start = len(cleaned_annotations)
        for paragraph_index, paragraph in enumerate(paragraphs, start=1):
            if not isinstance(paragraph, dict):
                issue_counts["invalid_paragraph_records"] += 1
                continue
            original_context = str(paragraph.get("context", ""))
            for qa in paragraph.get("qas", []):
                if not isinstance(qa, dict):
                    issue_counts["invalid_qa_records"] += 1
                    continue
                category = category_from_qa(qa)
                contract_categories.add(category)
                category_total[category] += 1
                answers = qa.get("answers", []) or []
                is_impossible = bool(qa.get("is_impossible", False))
                if answers:
                    category_positive[category] += 1
                if is_impossible and answers:
                    issue_counts["impossible_questions_with_answers"] += 1
                if not is_impossible and not answers:
                    issue_counts["possible_questions_without_answers"] += 1

                unique_answers: list[dict[str, Any]] = []
                seen_answers: set[tuple[str, int]] = set()
                annotation_verified = True
                for answer in answers:
                    total_answers += 1
                    evidence = str(answer.get("text", ""))
                    start = answer.get("answer_start")
                    key = (evidence, start if isinstance(start, int) else -1)
                    if key in seen_answers:
                        issue_counts["duplicate_answers_removed"] += 1
                        continue
                    seen_answers.add(key)
                    valid_offset = isinstance(start, int) and start >= 0
                    exact_match = (
                        valid_offset and original_context[start : start + len(evidence)] == evidence
                    )
                    if exact_match:
                        verified_answers += 1
                    else:
                        annotation_verified = False
                        issue_counts["answer_offset_or_text_mismatch"] += 1
                        if len(issue_examples["answer_offset_or_text_mismatch"]) < 10:
                            issue_examples["answer_offset_or_text_mismatch"].append(
                                {
                                    "title": title,
                                    "category": category,
                                    "answer_start": start,
                                    "evidence_preview": clean_text(evidence)[:160],
                                }
                            )
                    unique_answers.append(
                        {
                            "evidence_text": clean_text(evidence),
                            "original_answer_start": start,
                            "source_evidence_verified": exact_match,
                        }
                    )
                    answer_count_by_category[category] += 1

                cleaned_annotations.append(
                    {
                        "document_id": document_id,
                        "paragraph_index": paragraph_index,
                        "category": category,
                        "question": clean_text(str(qa.get("question", ""))),
                        "is_impossible": is_impossible,
                        "answers": unique_answers,
                        "all_source_evidence_verified": annotation_verified,
                    }
                )

        cleaned_contracts.append(
            {
                "document_id": document_id,
                "source_index": source_index,
                "title": title,
                "text": cleaned_text,
                "content_hash": content_hash,
                "character_count": len(cleaned_text),
                "word_count": len(cleaned_text.split()),
                "paragraph_count": len(cleaned_contexts),
                "clause_categories": sorted(contract_categories),
                "annotation_count": len(cleaned_annotations) - annotation_start,
                "source_dataset": "CUAD v1",
            }
        )

    duplicate_titles = {
        title: count for title, count in title_counts.items() if title and count > 1
    }
    duplicate_content = {
        digest: titles for digest, titles in content_hash_titles.items() if len(titles) > 1
    }
    train_titles = titles_from_split(TRAIN)
    test_titles = titles_from_split(TEST)
    main_titles = {record["title"].casefold() for record in cleaned_contracts}

    with (CLEAN_DIR / "contracts.jsonl").open("w", encoding="utf-8") as output:
        for record in cleaned_contracts:
            output.write(json.dumps(record, ensure_ascii=False) + "\n")
    with (CLEAN_DIR / "annotations.jsonl").open("w", encoding="utf-8") as output:
        for record in cleaned_annotations:
            output.write(json.dumps(record, ensure_ascii=False) + "\n")

    summary: dict[str, Any] = {
        "source": {
            "file": "data/CUADv1.json",
            "declared_version": payload.get("version"),
            "source_contract_records": len(source_records),
        },
        "cleaned": {
            "contracts_written": len(cleaned_contracts),
            "annotations_written": len(cleaned_annotations),
            "stable_document_ids_unique": len(seen_document_ids) == len(cleaned_contracts),
            "empty_cleaned_contracts": sum(not row["text"] for row in cleaned_contracts),
        },
        "text_distribution": {
            "characters": {
                "min": min(lengths, default=0),
                "p25": percentile(lengths, 0.25),
                "median": percentile(lengths, 0.50),
                "p75": percentile(lengths, 0.75),
                "p95": percentile(lengths, 0.95),
                "max": max(lengths, default=0),
                "mean": round(statistics.mean(lengths), 2) if lengths else 0,
            },
            "words": {
                "min": min(word_counts, default=0),
                "median": percentile(word_counts, 0.50),
                "p95": percentile(word_counts, 0.95),
                "max": max(word_counts, default=0),
                "mean": round(statistics.mean(word_counts), 2) if word_counts else 0,
            },
            "paragraphs_per_contract": dict(sorted(Counter(paragraphs_per_contract).items())),
        },
        "annotations": {
            "category_count": len(category_total),
            "total_questions": sum(category_total.values()),
            "total_answers": total_answers,
            "verified_answers": verified_answers,
            "answer_evidence_verification_rate": round(verified_answers / total_answers, 6)
            if total_answers
            else 0,
            "by_category": {
                category: {
                    "questions": category_total[category],
                    "positive_questions": category_positive[category],
                    "positive_rate": round(
                        category_positive[category] / category_total[category], 4
                    ),
                    "answers": answer_count_by_category[category],
                }
                for category in sorted(category_total)
            },
        },
        "duplicates": {
            "duplicate_normalized_titles": duplicate_titles,
            "duplicate_content_groups": duplicate_content,
        },
        "split_checks": {
            "train_titles": len(train_titles),
            "test_titles": len(test_titles),
            "train_test_title_overlap": len(train_titles & test_titles),
            "main_titles_missing_from_train_and_test": len(
                main_titles - train_titles - test_titles
            ),
            "split_titles_missing_from_main": len((train_titles | test_titles) - main_titles),
        },
        "issues": dict(sorted(issue_counts.items())),
        "issue_examples": dict(issue_examples),
        "verification": {},
    }

    with (CLEAN_DIR / "contracts.jsonl").open(encoding="utf-8") as source:
        reloaded_contracts = [json.loads(line) for line in source if line.strip()]
    with (CLEAN_DIR / "annotations.jsonl").open(encoding="utf-8") as source:
        reloaded_annotations = [json.loads(line) for line in source if line.strip()]
    summary["verification"] = {
        "contracts_jsonl_parseable": len(reloaded_contracts) == len(cleaned_contracts),
        "annotations_jsonl_parseable": len(reloaded_annotations) == len(cleaned_annotations),
        "all_contract_ids_unique": len({row["document_id"] for row in reloaded_contracts})
        == len(reloaded_contracts),
        "all_annotation_document_ids_resolve": all(
            row["document_id"] in seen_document_ids for row in reloaded_annotations
        ),
        "all_cleaned_contracts_nonempty": all(row["text"] for row in reloaded_contracts),
    }

    (REPORT_DIR / "eda_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (REPORT_DIR / "EDA_DATA_QUALITY_REPORT.md").write_text(render_report(summary), encoding="utf-8")
    print(json.dumps(summary["verification"], indent=2))


def render_report(summary: dict[str, Any]) -> str:
    source = summary["source"]
    cleaned = summary["cleaned"]
    chars = summary["text_distribution"]["characters"]
    words = summary["text_distribution"]["words"]
    annotations = summary["annotations"]
    splits = summary["split_checks"]
    issues = summary["issues"]
    verification = summary["verification"]
    categories = annotations["by_category"]
    sparsest = sorted(categories.items(), key=lambda item: item[1]["positive_rate"])[:8]
    richest = sorted(
        categories.items(), key=lambda item: item[1]["positive_questions"], reverse=True
    )[:8]

    verification_rows = "\n".join(
        f"| {key.replace('_', ' ').title()} | {'PASS' if value else 'FAIL'} |"
        for key, value in verification.items()
    )
    issue_rows = (
        "\n".join(
            f"| {key.replace('_', ' ').title()} | {value:,} |" for key, value in issues.items()
        )
        or "| No structural issues detected | 0 |"
    )
    richest_rows = "\n".join(
        f"| {name} | {values['positive_questions']:,} | {values['positive_rate']:.1%} | {values['answers']:,} |"
        for name, values in richest
    )
    sparse_rows = "\n".join(
        f"| {name} | {values['positive_questions']:,} | {values['positive_rate']:.1%} |"
        for name, values in sparsest
    )

    return f"""# CUAD EDA and Data Quality Report

## Technical summary

- **Usable for the first GraphRAG prototype:** {cleaned["contracts_written"]:,} unique, non-empty contracts were written to a clean JSONL layer with stable IDs.
- **Annotation traceability is measurable:** {annotations["verified_answers"]:,} of {annotations["total_answers"]:,} answer spans matched their recorded source offsets exactly ({annotations["answer_evidence_verification_rate"]:.2%}).
- **Class imbalance is material:** the {annotations["category_count"]} CUAD clause categories have widely different positive rates, so category-level evaluation is required.
- **Source files remain unchanged:** all cleaning was written to `data/clean/`; the original CUAD JSON files are still the evidence source.

## Dataset scope

| Measure | Value |
|---|---:|
| Declared source version | {source["declared_version"]} |
| Source contract records | {source["source_contract_records"]:,} |
| Clean contracts written | {cleaned["contracts_written"]:,} |
| Annotation records written | {cleaned["annotations_written"]:,} |
| Clause categories | {annotations["category_count"]:,} |
| Total labelled questions | {annotations["total_questions"]:,} |
| Total answer spans | {annotations["total_answers"]:,} |

The main record grain is one contract. The cleaned annotation grain is one
contract-paragraph-category question, with zero or more evidence spans.

## Contract-length profile

| Measure | Characters | Words |
|---|---:|---:|
| Minimum | {chars["min"]:,} | {words["min"]:,} |
| Median | {chars["median"]:,} | {words["median"]:,} |
| 95th percentile | {chars["p95"]:,} | {words["p95"]:,} |
| Maximum | {chars["max"]:,} | {words["max"]:,} |
| Mean | {chars["mean"]:,.0f} | {words["mean"]:,.0f} |

Contract sizes vary substantially. Use token-bounded section-aware chunking;
whole-document embedding or extraction would create inconsistent cost and recall.

## Most frequently positive clause categories

| Category | Positive questions | Positive rate | Answer spans |
|---|---:|---:|---:|
{richest_rows}

These categories provide the largest evidence pool for early extraction and
retrieval tests. Frequency should not be interpreted as business importance.

## Sparsest clause categories

| Category | Positive questions | Positive rate |
|---|---:|---:|
{sparse_rows}

Sparse categories need stratified evaluation. A single aggregate accuracy score
would be dominated by negative examples and common clause types.

## Integrity issues found during cleaning

| Check | Count |
|---|---:|
{issue_rows}

Answer mismatches were not silently repaired. Each cleaned answer retains its
original offset and a `source_evidence_verified` flag so downstream training and
evaluation can filter or review questionable spans.

## Split verification

| Check | Value |
|---|---:|
| Train titles detected | {splits["train_titles"]:,} |
| Test titles detected | {splits["test_titles"]:,} |
| Train/test title overlap | {splits["train_test_title_overlap"]:,} |
| Main titles absent from both splits | {splits["main_titles_missing_from_train_and_test"]:,} |
| Split titles absent from main dataset | {splits["split_titles_missing_from_main"]:,} |

Do not construct a new random train/test split until any existing split-title
discrepancies are understood. Contract-level separation is required to avoid
near-identical chunks leaking across evaluation boundaries.

## Clean-output verification

| Verification | Result |
|---|---:|
{verification_rows}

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
"""


if __name__ == "__main__":
    main()
