import hashlib
import re
from dataclasses import dataclass
from difflib import SequenceMatcher

SUFFIXES = {"corp": "corporation", "inc": "incorporated", "ltd": "limited", "co": "company"}


def normalized_name(value: str) -> str:
    words = re.sub(r"[^\w\s]", " ", value.casefold()).split()
    return " ".join(SUFFIXES.get(word, word) for word in words)


def canonical_id(entity_type: str, name: str) -> str:
    return f"entity_{hashlib.sha256((entity_type + ':' + normalized_name(name)).encode()).hexdigest()[:16]}"


@dataclass(frozen=True)
class Match:
    canonical_name: str
    method: str
    score: float


def resolve(
    name: str, aliases: list[str], known: dict[str, tuple[str, list[str]]], threshold: float = 0.94
) -> Match | None:
    candidates = {normalized_name(name), *(normalized_name(alias) for alias in aliases)}
    for key, (canonical, known_aliases) in known.items():
        known_names = {key, *(normalized_name(alias) for alias in known_aliases)}
        if candidates & known_names:
            return Match(canonical, "exact_or_alias", 1.0)
    scored = [
        (max(SequenceMatcher(None, left, key).ratio() for left in candidates), canonical)
        for key, (canonical, _aliases) in known.items()
    ]
    if scored and max(scored)[0] >= threshold:
        score, canonical = max(scored)
        return Match(canonical, "high_confidence_fuzzy", score)
    return None
