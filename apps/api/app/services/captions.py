"""SRT captions from known narration timings (no ASR pass needed)."""
from app.models.project import Scene


def _timestamp(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(scenes: list[Scene]) -> str:
    """One caption block per scene, timed by actual (post-TTS) durations."""
    blocks: list[str] = []
    cursor = 0.0
    for i, scene in enumerate(sorted(scenes, key=lambda s: s.index), start=1):
        start, end = cursor, cursor + scene.duration_s
        blocks.append(f"{i}\n{_timestamp(start)} --> {_timestamp(end)}\n{scene.narration}\n")
        cursor = end
    return "\n".join(blocks)
