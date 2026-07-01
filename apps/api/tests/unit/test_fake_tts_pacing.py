from app.providers.tts import estimate_speech_seconds


def test_longer_text_speaks_longer() -> None:
    short = estimate_speech_seconds("Hello there.")
    long = estimate_speech_seconds(" ".join(["word"] * 100))
    assert long > short


def test_minimum_duration_floor() -> None:
    assert estimate_speech_seconds("Hi.") >= 1.5
