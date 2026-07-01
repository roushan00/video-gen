"""Final assembly: concat scene clips → burn captions → (optional) music bed.

Command construction is separated from execution so tests can verify the exact
FFmpeg invocations without running them.
"""
import os

from app.core.config import settings
from app.models.project import Scene
from app.providers.ffmpeg_util import run_ffmpeg
from app.services.captions import build_srt


def build_concat_manifest(scenes: list[Scene], manifest_path: str) -> str:
    lines = [
        f"file '{os.path.abspath(s.clip_path)}'"
        for s in sorted(scenes, key=lambda x: x.index)
    ]
    with open(manifest_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return manifest_path


def concat_args(manifest_path: str, out_path: str) -> list[str]:
    return ["-f", "concat", "-safe", "0", "-i", manifest_path,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", out_path]


def captions_args(video_path: str, srt_path: str, out_path: str) -> list[str]:
    style = "FontSize=18,PrimaryColour=&Hffffff,OutlineColour=&H80000000,BorderStyle=3"
    return ["-i", video_path,
            "-vf", f"subtitles={srt_path}:force_style='{style}'",
            "-c:a", "copy", out_path]


def music_args(video_path: str, music_path: str, out_path: str) -> list[str]:
    """Duck music under narration at -22dB, keep video length."""
    return ["-i", video_path, "-i", music_path,
            "-filter_complex",
            "[1:a]volume=-22dB[m];[0:a][m]amix=inputs=2:duration=first[a]",
            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", out_path]


def assemble(scenes: list[Scene], work_dir: str, music_path: str | None = None) -> str:
    os.makedirs(work_dir, exist_ok=True)
    manifest = build_concat_manifest(scenes, os.path.join(work_dir, "concat.txt"))
    joined = os.path.join(work_dir, "joined.mp4")
    run_ffmpeg(concat_args(manifest, joined))

    srt_path = os.path.join(work_dir, "captions.srt")
    with open(srt_path, "w") as f:
        f.write(build_srt(scenes))
    final = os.path.join(work_dir, "final.mp4")
    run_ffmpeg(captions_args(joined, srt_path, final))

    if music_path and os.path.exists(music_path):
        with_music = os.path.join(work_dir, "final_music.mp4")
        run_ffmpeg(music_args(final, music_path, with_music))
        return with_music
    return final
