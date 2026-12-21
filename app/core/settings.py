from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    storage_dir: str = "./storage"
    max_upload_mb: int = 50
    embedding_model_name: str
    embedding_dim: int = 1024 #Note: should equal output size
    chunker: str = "structured"
    candidates_per_retriever: int = 50
    context_chunks: int = 5
    llm_provider: str
    llm_model: str
    llm_api_key: SecretStr | None = None
    prompt_version: str = "answer_v1"

@lru_cache
def get_settings() -> Settings:
    return Settings()
