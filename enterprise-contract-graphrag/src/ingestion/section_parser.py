import re
from dataclasses import dataclass

PATTERNS = [
    re.compile(r"^(ARTICLE)\s+([IVXLC]+|\d+)\s*[:.-]?\s*(.*)$", re.I),
    re.compile(r"^(SECTION)\s+(\d+(?:\.\d+)*)\s*[:.-]?\s*(.*)$", re.I),
    re.compile(r"^(\d+(?:\.\d+){0,3})[.)]?\s+([A-Z][^\n]{2,100})$"),
    re.compile(r"^([A-Z][A-Z0-9 &,()'/-]{3,90})$"),
]


@dataclass(frozen=True)
class Section:
    path: tuple[str, ...]
    text: str
    start: int
    end: int


def detect_heading(line: str) -> tuple[str, ...] | None:
    value = line.strip()
    if not value or len(value) > 120:
        return None
    for pattern in PATTERNS:
        match = pattern.match(value)
        if match:
            return tuple(part.strip().title() for part in match.groups() if part.strip())
    return None


def parse_sections(text: str) -> list[Section]:
    sections: list[Section] = []
    path: tuple[str, ...] = ("Preamble",)
    start = cursor = 0
    for line in text.splitlines(keepends=True):
        heading = detect_heading(line.rstrip("\n"))
        if heading and cursor > start and text[start:cursor].strip():
            sections.append(Section(path, text[start:cursor].strip(), start, cursor))
            start = cursor
        if heading:
            path = heading
        cursor += len(line)
    if text[start:cursor].strip():
        sections.append(Section(path, text[start:cursor].strip(), start, cursor))
    return sections or [Section(("Document",), text, 0, len(text))]
