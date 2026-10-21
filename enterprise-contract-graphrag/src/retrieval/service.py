from src.core.config import Settings, get_settings
from src.retrieval.demo import answer as demo_answer
from src.retrieval.hybrid import answer as hybrid_answer
from src.retrieval.models import Answer


async def ask(question: str, settings: Settings | None = None) -> Answer:
    settings = settings or get_settings()
    return (
        demo_answer(question, settings.retrieval_top_k)
        if settings.demo_mode
        else await hybrid_answer(question, settings)
    )
