"""Typed settings — fail fast. Render rates + budget caps live here."""
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "video-gen"
    env: Literal["local", "dev", "prod"] = "local"
    log_level: str = "INFO"

    database_url: str
    redis_url: str = "redis://localhost:6379/0"

    # fake = FFmpeg placeholder renders + canned LLM → real MP4, zero keys
    integration_mode: Literal["live", "fake"] = "fake"

    anthropic_api_key: str = ""
    llm_model: str = "claude-sonnet-4-6"
    llm_max_tokens: int = 4096

    elevenlabs_api_key: str = ""
    elevenlabs_voice_id: str = "21m00Tcm4TlvDq8ikWAM"
    heygen_api_key: str = ""
    heygen_avatar_id: str = ""
    runway_api_key: str = ""
    pexels_api_key: str = ""

    media_dir: str = "./media"          # S3 + CloudFront in prod
    video_width: int = 1280
    video_height: int = 720

    # ---- Budget / limits (server-enforced) ----
    max_scenes: int = 12
    max_scene_seconds: int = 30
    max_video_seconds: int = 300
    project_budget_usd: float = 100.0   # storyboard above this cannot be approved

    # Cost model ($/unit) for estimates
    rate_avatar_per_s: float = 0.20
    rate_generative_per_s: float = 0.50
    rate_broll_per_s: float = 0.02
    rate_tts_per_char: float = 0.0003


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
