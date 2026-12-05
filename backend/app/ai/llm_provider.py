"""LLM Provider Abstraction supporting OpenAI-compatible APIs and explicit local/demo fallback."""

from abc import ABC, abstractmethod
import json
import logging
from typing import Any, Dict, Optional

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """Abstract base class for AI generation and evaluation providers."""

    @property
    @abstractmethod
    def mode_name(self) -> str:
        """Return 'openai' or 'demo' to clearly identify inference source."""

    @abstractmethod
    def complete_json(self, system_prompt: str, user_prompt: str) -> Optional[Dict[str, Any]]:
        """Execute a structured JSON completion. Returns None if unavailable."""


class OpenAICompatibleProvider(LLMProvider):
    """OpenAI-compatible REST API provider (OpenAI, Azure, Groq, OpenRouter, Ollama, vLLM)."""

    def __init__(self, api_key: str, base_url: str, model: str, timeout: int = 30):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.timeout = timeout

    @property
    def mode_name(self) -> str:
        return "openai"

    def complete_json(self, system_prompt: str, user_prompt: str) -> Optional[Dict[str, Any]]:
        try:
            from openai import OpenAI

            client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
                timeout=self.timeout,
            )
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.3,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            return json.loads(content)
        except Exception as exc:
            logger.warning("OpenAI-compatible API call failed (%s); falling back to local mode.", exc)
            return None


class LocalFallbackProvider(LLMProvider):
    """Explicit local/demo mode provider when external LLM API keys are not configured."""

    @property
    def mode_name(self) -> str:
        return "demo"

    def complete_json(self, system_prompt: str, user_prompt: str) -> Optional[Dict[str, Any]]:
        # Local modules implement dedicated deterministic NLP/ML logic when this returns None.
        return None


def get_llm_provider() -> LLMProvider:
    """Resolve the active LLM provider based on configuration."""
    mode = settings.AI_PROVIDER_MODE.lower().strip()
    if mode == "local":
        return LocalFallbackProvider()
    if mode in ("auto", "openai") and settings.is_llm_configured:
        return OpenAICompatibleProvider(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,
            model=settings.LLM_MODEL,
            timeout=settings.LLM_TIMEOUT_SECONDS,
        )
    return LocalFallbackProvider()
