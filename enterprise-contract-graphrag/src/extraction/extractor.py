import asyncio
import json
import logging

from pydantic import ValidationError

from src.core.config import Settings
from src.extraction.cache import FileCache, cache_key
from src.extraction.prompt import build_prompt
from src.extraction.schemas import ExtractionResponse
from src.extraction.validation import validate_response
from src.providers import ModelProvider

logger = logging.getLogger(__name__)


async def extract(
    settings: Settings,
    provider: ModelProvider,
    cache: FileCache,
    title: str,
    section_path: tuple[str, ...],
    chunk_id: str,
    text: str,
) -> tuple[ExtractionResponse | None, int, list[str]]:
    key = cache_key(text, settings.llm_model)
    cached = cache.get(key)
    if cached:
        return cached, 0, []
    errors: list[str] = []
    for attempt in range(1, settings.extraction_max_retries + 1):
        try:
            content, _raw = await provider.json_completion(
                build_prompt(title, section_path, chunk_id, text)
            )
            response = ExtractionResponse.model_validate(json.loads(content))
            validate_response(response, chunk_id, text)
            cache.put(key, response)
            return response, attempt, errors
        except (json.JSONDecodeError, ValidationError, ValueError) as error:
            errors.append(f"{type(error).__name__}: {str(error)[:500]}")
            logger.warning(
                "extraction_retry",
                extra={
                    "chunk_id": chunk_id,
                    "attempt": attempt,
                    "error_type": type(error).__name__,
                },
            )
            if attempt < settings.extraction_max_retries:
                await asyncio.sleep(2 ** (attempt - 1))
    return None, settings.extraction_max_retries, errors
