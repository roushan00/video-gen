"""TTS providers: ElevenLabs (live) + FFmpeg silent placeholder (fake)."""
import httpx

from app.core.config import settings
from app.core.exceptions import RenderError
from app.providers.ffmpeg_util import probe_duration, run_ffmpeg
from app.providers.interfaces import TtsResult

WORDS_PER_SECOND = 2.6  # natural narration pace — used by fake + estimates


def estimate_speech_seconds(text: str) -> float:
    return max(1.5, len(text.split()) / WORDS_PER_SECOND)


class ElevenLabsTtsProvider:
    def synthesize(self, text: str, out_path: str) -> TtsResult:
        resp = httpx.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{settings.elevenlabs_voice_id}",
            headers={"xi-api-key": settings.elevenlabs_api_key},
            json={"text": text, "model_id": "eleven_turbo_v2_5"},
            timeout=120,
        )
        if resp.status_code != 200:
            raise RenderError(f"TTS failed: {resp.status_code}")
        with open(out_path, "wb") as f:
            f.write(resp.content)
        return TtsResult(audio_path=out_path, duration_s=probe_duration(out_path))


class FakeTtsProvider:
    """Silent audio sized to natural speech pace — keeps timings realistic."""

    def synthesize(self, text: str, out_path: str) -> TtsResult:
        duration = estimate_speech_seconds(text)
        run_ffmpeg([
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
            "-t", f"{duration:.2f}", "-q:a", "9", out_path,
        ])
        return TtsResult(audio_path=out_path, duration_s=duration)
