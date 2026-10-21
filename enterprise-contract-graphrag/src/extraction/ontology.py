from enum import StrEnum


class EntityType(StrEnum):
    AGREEMENT = "Agreement"
    PARTY = "Party"
    CLAUSE = "Clause"
    JURISDICTION = "Jurisdiction"
    DATE = "Date"
    OBLIGATION = "Obligation"
    PRODUCT_OR_ASSET = "ProductOrAsset"
    SOURCE_CHUNK = "SourceChunk"


class RelationshipType(StrEnum):
    PARTY_TO = "PARTY_TO"
    CONTAINS_CLAUSE = "CONTAINS_CLAUSE"
    GOVERNED_BY = "GOVERNED_BY"
    EFFECTIVE_ON = "EFFECTIVE_ON"
    EXPIRES_ON = "EXPIRES_ON"
    REQUIRES = "REQUIRES"
    RESTRICTS = "RESTRICTS"
    APPLIES_TO = "APPLIES_TO"
    SUPPORTED_BY = "SUPPORTED_BY"
    REFERENCES = "REFERENCES"
