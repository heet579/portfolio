from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.extraction.ontology import EntityType, RelationshipType


class Entity(BaseModel):
    model_config = ConfigDict(extra="forbid")
    temporary_id: str
    entity_type: EntityType
    canonical_name: str
    aliases: list[str] = Field(default_factory=list)
    description: str = ""
    source_chunk_id: str
    evidence_text: str
    confidence: float = Field(ge=0, le=1)

    @field_validator("canonical_name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("canonical_name cannot be blank")
        return value

    @field_validator("aliases")
    @classmethod
    def dedupe_aliases(cls, values: list[str], info: object) -> list[str]:
        canonical = getattr(info, "data", {}).get("canonical_name", "").casefold()
        seen: set[str] = set()
        output: list[str] = []
        for value in values:
            clean = value.strip()
            key = clean.casefold()
            if clean and key != canonical and key not in seen:
                seen.add(key)
                output.append(clean)
        return output


class Relationship(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_temporary_id: str
    relationship_type: RelationshipType
    target_temporary_id: str
    source_chunk_id: str
    evidence_text: str
    confidence: float = Field(ge=0, le=1)


class ExtractionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    entities: list[Entity] = Field(default_factory=list)
    relationships: list[Relationship] = Field(default_factory=list)
