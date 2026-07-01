from unittest.mock import MagicMock

from app.services.captions import build_srt


def make_scene(index: int, narration: str, duration_s: float) -> MagicMock:
    scene = MagicMock()
    scene.index = index
    scene.narration = narration
    scene.duration_s = duration_s
    return scene


def test_srt_timing_is_cumulative() -> None:
    srt = build_srt([
        make_scene(0, "First scene.", 5.0),
        make_scene(1, "Second scene.", 7.5),
    ])
    assert "00:00:00,000 --> 00:00:05,000" in srt
    assert "00:00:05,000 --> 00:00:12,500" in srt
    assert "First scene." in srt and "Second scene." in srt


def test_srt_blocks_numbered_in_scene_order() -> None:
    srt = build_srt([make_scene(1, "B", 3), make_scene(0, "A", 3)])
    first_block = srt.split("\n\n")[0]
    assert first_block.startswith("1\n")
    assert "A" in first_block  # sorted by index, not input order
