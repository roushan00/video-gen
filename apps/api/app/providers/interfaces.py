"""Provider protocols — vendors are swappable, services depend only on these."""
from typing import Protocol

from pydantic import BaseModel


class TtsResult(BaseModel):
    audio_path: str
    duration_s: float


class TtsProvider(Protocol):
    def synthesize(self, text: str, out_path: str) -> TtsResult: ...


class VisualProvider(Protocol):
    def render(self, prompt: str, duration_s: float, out_path: str) -> str:
        """Render a silent video clip of duration_s; returns the file path."""
        ...


class AvatarProvider(Protocol):
    def render_talking_head(self, narration_audio: str, duration_s: float, out_path: str) -> str:
        """Render a talking-head clip lip-synced to the narration audio."""
        ...
