"""Live vs fake wiring — one place."""
from app.core.config import settings
from app.models.enums import VisualType
from app.providers.interfaces import AvatarProvider, TtsProvider, VisualProvider
from app.providers.tts import ElevenLabsTtsProvider, FakeTtsProvider
from app.providers.visuals import (
    FakeAvatarProvider, FakeVisualProvider, HeyGenAvatarProvider,
    PexelsBrollProvider, RunwayGenerativeProvider,
)


def get_tts() -> TtsProvider:
    if settings.integration_mode == "live":
        return ElevenLabsTtsProvider()
    return FakeTtsProvider()


def get_avatar() -> AvatarProvider:
    if settings.integration_mode == "live":
        return HeyGenAvatarProvider()
    return FakeAvatarProvider()


def get_visual(visual_type: VisualType) -> VisualProvider:
    if settings.integration_mode == "live":
        if visual_type == VisualType.GENERATIVE:
            return RunwayGenerativeProvider()
        return PexelsBrollProvider()
    return FakeVisualProvider(visual_type.value)
