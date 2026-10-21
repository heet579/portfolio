import hashlib
from pathlib import Path

from src.extraction.schemas import ExtractionResponse


def cache_key(
    text: str, model: str, prompt_version: str = "1.0.0", ontology_version: str = "1.0.0"
) -> str:
    return hashlib.sha256(
        "\x1f".join([text, model, prompt_version, ontology_version]).encode()
    ).hexdigest()


class FileCache:
    def __init__(self, directory: Path = Path("data/cache")) -> None:
        self.directory = directory

    def get(self, key: str) -> ExtractionResponse | None:
        path = self.directory / f"{key}.json"
        return (
            ExtractionResponse.model_validate_json(path.read_text(encoding="utf-8"))
            if path.exists()
            else None
        )

    def put(self, key: str, response: ExtractionResponse) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        path = self.directory / f"{key}.json"
        temporary = path.with_suffix(".tmp")
        temporary.write_text(response.model_dump_json(indent=2), encoding="utf-8")
        temporary.replace(path)
