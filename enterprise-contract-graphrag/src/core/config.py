from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "development"
    log_level: str = "INFO"
    demo_mode: bool = True
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "contract_graphrag"
    postgres_user: str = "contract_app"
    postgres_password: SecretStr = SecretStr("")
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: SecretStr = SecretStr("")
    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: SecretStr = SecretStr("")
    llm_model: str = "gpt-4.1-mini"
    embedding_base_url: str = "https://api.openai.com/v1"
    embedding_api_key: SecretStr = SecretStr("")
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536
    chunk_target_tokens: int = 1000
    chunk_overlap_tokens: int = 125
    extraction_max_retries: int = 3
    retrieval_top_k: int = 6
    api_url: str = "http://localhost:8000"

    @property
    def database_url(self) -> str:
        password = self.postgres_password.get_secret_value()
        return f"postgresql+psycopg://{self.postgres_user}:{password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
