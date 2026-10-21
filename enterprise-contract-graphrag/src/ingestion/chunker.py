from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, replace

from src.ingestion.section_parser import Section, parse_sections


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    document_id: str
    section_path: tuple[str, ...]
    text: str
    token_count: int
    character_start: int
    character_end: int
    previous_chunk_id: str | None
    next_chunk_id: str | None
    chunk_hash: str

    @property
    def word_count(self) -> int:
        return len(self.text.split())


def document_id(text: str) -> str:
    return f"contract_{hashlib.sha256(text.encode()).hexdigest()[:12]}"


def estimate_tokens(text: str) -> int:
    return max(1, round(len(re.findall(r"\w+|[^\w\s]", text)) * 1.25))


def _sentence_spans(text: str) -> list[tuple[int, int]]:
    boundaries = [0]
    boundaries.extend(match.end() for match in re.finditer(r"(?<=[.!?;])\s+(?=[A-Z0-9(])", text))
    boundaries.append(len(text))
    return [(a, b) for a, b in zip(boundaries, boundaries[1:], strict=False) if text[a:b].strip()]


def _chunk_section(
    identifier: str, section: Section, target_tokens: int, overlap_tokens: int, ordinal: int
) -> tuple[list[Chunk], int]:
    spans = _sentence_spans(section.text)
    output: list[Chunk] = []
    cursor = 0
    while cursor < len(spans):
        end = cursor
        parts: list[str] = []
        while end < len(spans):
            part = section.text[spans[end][0] : spans[end][1]].strip()
            if parts and estimate_tokens(" ".join(parts + [part])) > target_tokens:
                break
            parts.append(part)
            end += 1
        value = " ".join(parts).strip()
        local_start, local_end = spans[cursor][0], spans[end - 1][1]
        chunk_identifier = f"{identifier}_chunk_{ordinal:04d}"
        output.append(
            Chunk(
                chunk_identifier,
                identifier,
                section.path,
                value,
                estimate_tokens(value),
                section.start + local_start,
                section.start + local_end,
                None,
                None,
                hashlib.sha256(value.encode()).hexdigest(),
            )
        )
        ordinal += 1
        if end >= len(spans):
            break
        overlap_start = end
        overlap = 0
        while overlap_start > cursor and overlap < overlap_tokens:
            overlap_start -= 1
            overlap += estimate_tokens(
                section.text[spans[overlap_start][0] : spans[overlap_start][1]]
            )
        cursor = max(cursor + 1, overlap_start)
    return output, ordinal


def chunk_contract(text: str, target_tokens: int = 1000, overlap_tokens: int = 125) -> list[Chunk]:
    if target_tokens <= 0 or overlap_tokens < 0 or overlap_tokens >= target_tokens:
        raise ValueError("require target_tokens > overlap_tokens >= 0")
    identifier = document_id(text)
    chunks: list[Chunk] = []
    ordinal = 1
    for section in parse_sections(text):
        created, ordinal = _chunk_section(
            identifier, section, target_tokens, overlap_tokens, ordinal
        )
        chunks.extend(created)
    return [
        replace(
            chunk,
            previous_chunk_id=chunks[index - 1].chunk_id if index else None,
            next_chunk_id=chunks[index + 1].chunk_id if index + 1 < len(chunks) else None,
        )
        for index, chunk in enumerate(chunks)
    ]
