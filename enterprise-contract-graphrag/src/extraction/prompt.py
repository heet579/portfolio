from src.extraction.ontology import EntityType, RelationshipType

PROMPT_VERSION = "1.0.0"


def build_prompt(title: str, section_path: tuple[str, ...], chunk_id: str, text: str) -> str:
    return f"""Extract facts from this commercial contract chunk using only the supplied text.
Return strict JSON matching the provided schema with entities and relationships arrays. Both may be empty.
Allowed entity types: {", ".join(item.value for item in EntityType)}.
Allowed relationship types: {", ".join(item.value for item in RelationshipType)}.
Do not guess missing parties, dates, jurisdictions, obligations, or relationships.
Use canonical legal names; preserve identified abbreviations as aliases.
Do not create generic entities named agreement, company, party, law, or clause.
A Clause is the actual operative contract provision, not merely a CUAD category label.
Copy exact evidence_text from the chunk. Every source_chunk_id must be {chunk_id}.
Relationship endpoints must be temporary IDs returned in the same response.
Return JSON only, with no Markdown.

Document: {title}
Section: {" > ".join(section_path)}
Chunk ID: {chunk_id}
Text:
{text}
"""
