"""Anthropic client wrapper. ALL LLM access goes through here.

- Structured output: ask for JSON, validate with the given Pydantic model,
  one repair retry, then raise LlmOutputError (caller flags for human).
- Sync (workers are sync Celery).
"""
import json
from typing import TypeVar

from anthropic import Anthropic
from pydantic import BaseModel, ValidationError

from app.core.config import settings
from app.core.exceptions import LlmOutputError

T = TypeVar("T", bound=BaseModel)


class LlmClient:
    def __init__(self, api_key: str | None = None) -> None:
        self._client = Anthropic(api_key=api_key or settings.anthropic_api_key)

    def complete(self, system: str, user: str) -> str:
        response = self._client.messages.create(
            model=settings.llm_model,
            max_tokens=settings.llm_max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        block = response.content[0]
        if block.type != "text":
            raise LlmOutputError("Expected text response")
        return block.text

    def complete_structured(self, system: str, user: str, schema: type[T]) -> T:
        instruction = (
            f"{user}\n\nRespond with ONLY valid JSON matching this schema, no prose:\n"
            f"{json.dumps(schema.model_json_schema())}"
        )
        raw = self.complete(system, instruction)
        for attempt in range(2):
            try:
                return schema.model_validate_json(_extract_json(raw))
            except (ValidationError, ValueError):
                if attempt == 0:
                    raw = self.complete(
                        system,
                        f"Fix this into valid JSON matching the schema. Output JSON only.\n"
                        f"Schema: {json.dumps(schema.model_json_schema())}\nBad output: {raw}",
                    )
        raise LlmOutputError("LLM output failed schema validation after retry")


def _extract_json(text: str) -> str:
    """Tolerate markdown fences around JSON."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        text = text.removeprefix("json")
    return text.strip()
