"""LLM wiring: live Anthropic vs canned fake."""
from functools import lru_cache
from typing import Any

from app.core.config import settings


@lru_cache
def get_llm() -> Any:  # LlmClient duck-type
    if settings.integration_mode == "live":
        from app.core.llm import LlmClient

        return LlmClient()
    from app.services.script_service import FakeScriptLlm

    return FakeScriptLlm()
