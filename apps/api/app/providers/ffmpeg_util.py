"""Shared FFmpeg invocation — explicit args, no shell, stderr captured."""
import subprocess

from app.core.exceptions import RenderError


def run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *args]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if result.returncode != 0:
        raise RenderError(f"ffmpeg failed: {result.stderr[-500:]}")


def probe_duration(path: str) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode != 0:
        raise RenderError(f"ffprobe failed: {result.stderr[-300:]}")
    return float(result.stdout.strip())
