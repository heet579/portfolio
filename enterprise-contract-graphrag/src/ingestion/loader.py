from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATASET = PROJECT_ROOT / "data" / "CUADv1.json"


@dataclass(frozen=True)
class Contract:
    index: int
    title: str
    text: str
    clause_categories: tuple[str, ...]


def load_contracts(dataset_path: Path = DEFAULT_DATASET) -> list[Contract]:
    payload = json.loads(dataset_path.read_text(encoding="utf-8"))
    contracts: list[Contract] = []
    for index, item in enumerate(payload.get("data", []), start=1):
        paragraphs = item.get("paragraphs", [])
        text = "\n\n".join(
            paragraph.get("context", "").strip()
            for paragraph in paragraphs
            if paragraph.get("context", "").strip()
        )
        categories = {
            question.get("id", "").rsplit("__", maxsplit=1)[-1]
            for paragraph in paragraphs
            for question in paragraph.get("qas", [])
            if "__" in question.get("id", "")
        }
        contracts.append(
            Contract(
                index=index,
                title=item.get("title", f"contract_{index}"),
                text=text,
                clause_categories=tuple(sorted(categories)),
            )
        )
    return contracts
