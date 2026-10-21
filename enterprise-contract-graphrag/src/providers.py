from typing import Any

from openai import AsyncOpenAI

from src.core.config import Settings
from src.extraction.schemas import ExtractionResponse


class ModelProvider:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.llm = AsyncOpenAI(
            base_url=settings.llm_base_url, api_key=settings.llm_api_key.get_secret_value()
        )
        self.embeddings = AsyncOpenAI(
            base_url=settings.embedding_base_url,
            api_key=settings.embedding_api_key.get_secret_value(),
        )

    async def json_completion(self, prompt: str) -> tuple[str, dict[str, Any]]:
        schema = ExtractionResponse.model_json_schema()
        try:
            response = await self.llm.chat.completions.create(
                model=self.settings.llm_model,
                temperature=0,
                messages=[{"role": "user", "content": prompt}],
                response_format={
                    "type": "json_schema",
                    "json_schema": {"name": "contract_facts", "strict": True, "schema": schema},
                },
            )
        except Exception as error:
            message = str(error).casefold()
            if "json_schema" not in message and "response_format" not in message:
                raise
            response = await self.llm.chat.completions.create(
                model=self.settings.llm_model,
                temperature=0,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
            )
        return response.choices[0].message.content or "{}", response.model_dump(mode="json")

    async def embed(self, texts: list[str]) -> list[list[float]]:
        response = await self.embeddings.embeddings.create(
            model=self.settings.embedding_model,
            input=texts,
            dimensions=self.settings.embedding_dimensions,
        )
        return [item.embedding for item in response.data]

    async def answer(self, question: str, context: str) -> str:
        response = await self.llm.chat.completions.create(
            model=self.settings.llm_model,
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content": "Answer only from the supplied evidence. Cite chunk IDs in square brackets. If evidence is insufficient, say so.",
                },
                {"role": "user", "content": f"Question: {question}\n\nEvidence:\n{context}"},
            ],
        )
        return response.choices[0].message.content or "Insufficient evidence."
