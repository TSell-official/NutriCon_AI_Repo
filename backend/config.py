"""Backend configuration loaded from environment variables."""

from __future__ import annotations

import os
from pathlib import Path
from functools import lru_cache

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from .env file."""

    # App
    app_name: str = "NutriCon AI"
    app_env: str = "development"
    app_debug: bool = True
    app_port: int = 8000
    app_host: str = "0.0.0.0"
    secret_key: str = "change-me"

    # Database
    database_url: str = "sqlite:///./nutricon.db"

    # LLM Provider
    llm_provider: str = "cerebras"

    # Cerebras
    cerebras_api_key: str = ""
    cerebras_model: str = "llama-4-scout-17b-16e-instruct"
    cerebras_base_url: str = "https://api.cerebras.ai/v1"

    # OpenAI-compatible
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"

    # Local model
    local_model_url: str = "http://localhost:11434/v1"
    local_model_name: str = "llama3"

    # Frontend / CORS
    frontend_url: str = "http://localhost:5173"
    cors_origins: str = "http://localhost:5173,http://localhost:3000,http://localhost:8080"

    # Cache
    cache_ttl: int = 3600
    cache_max_size: int = 1000

    # Logging
    log_level: str = "INFO"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def db_path(self) -> str:
        url = self.database_url
        if url.startswith("sqlite:///"):
            return url.replace("sqlite:///", "")
        return url

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    model_config = {
        "env_file": os.path.join(Path(__file__).resolve().parent, ".env"),
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache()
def get_settings() -> Settings:
    return Settings()
