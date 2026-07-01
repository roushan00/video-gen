"""Visual providers.

Live classes are thin API stubs (HeyGen/Runway/Pexels request shapes change —
verify against current docs before production). Fakes render REAL clips with
FFmpeg so the whole pipeline produces a playable MP4 locally.
"""
import textwrap

import httpx

from app.core.config import settings
from app.core.exceptions import RenderError
from app.providers.ffmpeg_util import run_ffmpeg

_SIZE = f"{settings.video_width}x{settings.video_height}"

# Scene-type color palette for fake renders (avatar/generative/broll distinguishable)
_COLORS = {"avatar": "#1e3a5f", "generative": "#3b1f5e", "broll": "#1f4d3b"}


def _escape_drawtext(text: str) -> str:
    return text.replace("\\", "").replace("'", "’").replace(":", "\\:").replace("%", "")


class FakeVisualProvider:
    """Colored background + wrapped prompt text, exact duration."""

    def __init__(self, style: str) -> None:
        self._style = style

    def render(self, prompt: str, duration_s: float, out_path: str) -> str:
        wrapped = _escape_drawtext("\n".join(textwrap.wrap(prompt, width=46)[:6]))
        label = _escape_drawtext(f"[{self._style} scene]")
        color = _COLORS.get(self._style, "#333333")
        run_ffmpeg([
            "-f", "lavfi",
            "-i", f"color=c={color}:s={_SIZE}:d={duration_s:.2f}:r=25",
            "-vf",
            (
                f"drawtext=text='{label}':fontcolor=white@0.6:fontsize=28:x=40:y=40,"
                f"drawtext=text='{wrapped}':fontcolor=white:fontsize=34:"
                f"x=(w-text_w)/2:y=(h-text_h)/2"
            ),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", out_path,
        ])
        return out_path


class FakeAvatarProvider:
    def render_talking_head(self, narration_audio: str, duration_s: float, out_path: str) -> str:
        return FakeVisualProvider("avatar").render(
            "Presenter speaking to camera", duration_s, out_path
        )


class HeyGenAvatarProvider:
    """Live stub: POST video generate → poll → download. Verify API shape first."""

    def render_talking_head(self, narration_audio: str, duration_s: float, out_path: str) -> str:
        raise RenderError(
            "HeyGen provider not configured — implement against current API docs "
            "(https://docs.heygen.com) and set HEYGEN_API_KEY/HEYGEN_AVATAR_ID"
        )


class RunwayGenerativeProvider:
    """Live stub: POST gen task → poll → download. Verify API shape first."""

    def render(self, prompt: str, duration_s: float, out_path: str) -> str:
        raise RenderError(
            "Runway provider not configured — implement against current API docs "
            "(https://docs.dev.runwayml.com) and set RUNWAY_API_KEY"
        )


class PexelsBrollProvider:
    """Stock b-roll: search → download best match → trim/scale to duration."""

    def render(self, prompt: str, duration_s: float, out_path: str) -> str:
        resp = httpx.get(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": settings.pexels_api_key},
            params={"query": prompt, "per_page": 1, "orientation": "landscape"},
            timeout=30,
        )
        videos = resp.json().get("videos", [])
        if not videos:
            raise RenderError(f"No stock footage for '{prompt}'")
        url = videos[0]["video_files"][0]["link"]
        raw = out_path + ".src.mp4"
        with httpx.stream("GET", url, timeout=120) as r, open(raw, "wb") as f:
            for chunk in r.iter_bytes():
                f.write(chunk)
        run_ffmpeg([
            "-i", raw, "-t", f"{duration_s:.2f}",
            "-vf", f"scale={_SIZE}:force_original_aspect_ratio=increase,crop={_SIZE}",
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", out_path,
        ])
        return out_path
