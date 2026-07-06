"""FastAPI dependency injection."""

from __future__ import annotations
from functools import lru_cache
from fastapi import Depends, HTTPException
from config import get_settings
from services.llm_provider import LLMProvider
from services.cerebras_provider import CerebrasProvider
from services.openai_provider import OpenAIProvider
from services.local_provider import LocalProvider
from agents.orchestrator import Orchestrator


@lru_cache()
def get_llm_provider() -> LLMProvider:
    """Get the configured LLM provider."""
    settings = get_settings()
    provider = settings.llm_provider.lower()

    if provider == "cerebras":
        return CerebrasProvider(
            api_key=settings.cerebras_api_key,
            model=settings.cerebras_model,
            base_url=settings.cerebras_base_url,
        )
    elif provider == "openai":
        return OpenAIProvider(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            base_url=settings.openai_base_url,
        )
    elif provider == "local":
        return LocalProvider(
            base_url=settings.local_model_url,
            model=settings.local_model_name,
        )
    else:
        # Default to Cerebras
        return CerebrasProvider(
            api_key=settings.cerebras_api_key,
            model=settings.cerebras_model,
            base_url=settings.cerebras_base_url,
        )


_orchestrator: Orchestrator | None = None


def get_orchestrator() -> Orchestrator:
    """Get singleton orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        llm = get_llm_provider()
        
        # Instantiate a dedicated vision provider (OpenAI supports vision natively)
        settings = get_settings()
        vision_llm = OpenAIProvider(
            api_key=settings.openai_api_key,
            model="gpt-4o-mini",
            base_url=settings.openai_base_url,
        )
        
        _orchestrator = Orchestrator(llm, vision_llm=vision_llm)
    return _orchestrator
