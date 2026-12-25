from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    project_name: str = "Placement Readiness Portal"
    environment: str = "development"
    demo_mode: bool = True

    database_url: str = "sqlite:///./placement_portal.db"
    jwt_secret_key: str = "change-this-before-production"
    access_token_expire_minutes: int = 1440

    frontend_origin: str = "http://localhost:5173"

    openai_api_key: str | None = None
    openai_chat_model: str = "gpt-4.1-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    vector_backend: str = Field(default="local", pattern="^(local|pinecone)$")
    pinecone_api_key: str | None = None
    pinecone_index_name: str | None = None
    pinecone_namespace: str = "placement-readiness"

    rag_top_k: int = 5
    rag_min_score: float = 0.18
    max_upload_bytes: int = 10 * 1024 * 1024

    storage_dir: Path = Path("storage")
    upload_dir: Path = Path("storage/uploads")
    local_vector_path: Path = Path("storage/vector_store.json")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.local_vector_path.parent.mkdir(parents=True, exist_ok=True)
    return settings
