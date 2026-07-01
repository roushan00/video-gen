"""LLM structured-output bounds — hallucinated storyboards must fail validation."""
import pytest
from pydantic import ValidationError

from app.schemas.video import ProjectCreate, StoryboardResult


def test_scene_duration_capped_at_30s() -> None:
    with pytest.raises(ValidationError):
        StoryboardResult.model_validate({
            "scenes": [{"narration": "Long scene narration", "visual_type": "broll",
                        "visual_prompt": "endless shot", "duration_s": 45}]
        })


def test_max_12_scenes() -> None:
    scene = {"narration": "Some narration", "visual_type": "broll",
             "visual_prompt": "a shot", "duration_s": 5}
    with pytest.raises(ValidationError):
        StoryboardResult.model_validate({"scenes": [scene] * 13})


def test_project_requires_brief_or_script() -> None:
    with pytest.raises(ValidationError):
        ProjectCreate.model_validate({"title": "X", "kind": "marketing"})


def test_project_accepts_brief_only() -> None:
    project = ProjectCreate.model_validate(
        {"title": "X", "kind": "marketing", "brief": "Sell the thing"}
    )
    assert project.script == ""
