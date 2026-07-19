"""
Application configuration.

Centralized, typed configuration loaded from environment variables using
Pydantic Settings. All other modules should import `get_settings()` rather
than reading `os.environ` directly, so configuration stays testable and
overridable.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root: two levels up from this file (app/core/config.py -> app -> root)
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Strongly typed application settings, sourced from environment / .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---------------------------------------------------
    app_name: str = Field(default="Company Knowledge Base")
    app_env: str = Field(default="development", description="development | staging | production")
    app_version: str = Field(default="1.0.0")
    debug: bool = Field(default=True)
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    cors_origins: str = Field(default="*", description="Comma-separated list of allowed origins")

    # --- OpenAI ----------------------------------------------------------
    openai_api_key: str = Field(default="", description="OpenAI API key")
    openai_chat_model: str = Field(default="gpt-4.1-mini")
    openai_embedding_model: str = Field(default="text-embedding-3-small")
    openai_request_timeout: int = Field(default=60)

    # --- RAG / chunking ----------------------------------------------------
    chunk_size: int = Field(default=1000, ge=100, le=8000)
    chunk_overlap: int = Field(default=150, ge=0, le=2000)
    top_k_results: int = Field(default=4, ge=1, le=20)
    max_conversation_turns: int = Field(default=12, ge=1, le=100)

    # --- Storage ----------------------------------------------------------
    upload_dir: Path = Field(default=BASE_DIR / "data" / "uploads")
    vector_store_dir: Path = Field(default=BASE_DIR / "data" / "vector_store")
    log_dir: Path = Field(default=BASE_DIR / "logs")
    database_url: str = Field(default=f"sqlite:///{BASE_DIR / 'data' / 'knowledge_base.db'}")

    # --- Uploads -----------------------------------------------------------
    max_upload_size_mb: int = Field(default=25, ge=1, le=500)
    allowed_extensions: str = Field(default=".pdf,.md,.markdown,.txt,.docx")

    # --- Logging -------------------------------------------------------
    log_level: str = Field(default="INFO")
    log_to_file: bool = Field(default=True)

    @field_validator("upload_dir", "vector_store_dir", "log_dir", mode="before")
    @classmethod
    def _coerce_path(cls, value: str | Path) -> Path:
        return Path(value)

    @property
    def cors_origins_list(self) -> list[str]:
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def allowed_extensions_set(self) -> set[str]:
        return {ext.strip().lower() for ext in self.allowed_extensions.split(",") if ext.strip()}

    def ensure_directories(self) -> None:
        """Create all required runtime directories if they do not exist."""
        for directory in (self.upload_dir, self.vector_store_dir, self.log_dir):
            directory.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton Settings instance."""
    settings = Settings()
    settings.ensure_directories()
    return settings
