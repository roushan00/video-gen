"""Verify exact FFmpeg invocations without executing them."""
from app.services.assembler import captions_args, concat_args, music_args


def test_concat_uses_manifest_and_h264() -> None:
    args = concat_args("/tmp/concat.txt", "/tmp/out.mp4")
    assert args[:4] == ["-f", "concat", "-safe", "0"]
    assert "libx264" in args and "/tmp/out.mp4" == args[-1]


def test_captions_burn_subtitles_without_reencoding_audio() -> None:
    args = captions_args("in.mp4", "subs.srt", "out.mp4")
    vf = args[args.index("-vf") + 1]
    assert vf.startswith("subtitles=subs.srt")
    assert args[args.index("-c:a") + 1] == "copy"


def test_music_is_ducked_and_video_copied() -> None:
    args = music_args("in.mp4", "music.mp3", "out.mp4")
    fc = args[args.index("-filter_complex") + 1]
    assert "volume=-22dB" in fc and "amix" in fc
    assert args[args.index("-c:v") + 1] == "copy"
