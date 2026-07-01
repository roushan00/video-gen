from unittest.mock import MagicMock

import pytest

from app.core.exceptions import BudgetExceededError
from app.models.enums import VisualType
from app.services.cost_estimator import enforce_budget, estimate_cost_usd


def make_scene(visual_type: VisualType, duration_s: float, narration: str = "n" * 100) -> MagicMock:
    scene = MagicMock()
    scene.visual_type = visual_type
    scene.duration_s = duration_s
    scene.narration = narration
    return scene


def test_generative_costs_more_than_broll() -> None:
    generative = estimate_cost_usd([make_scene(VisualType.GENERATIVE, 10)])
    broll = estimate_cost_usd([make_scene(VisualType.BROLL, 10)])
    assert generative > broll


def test_estimate_sums_scenes() -> None:
    one = estimate_cost_usd([make_scene(VisualType.AVATAR, 10)])
    two = estimate_cost_usd([make_scene(VisualType.AVATAR, 10)] * 2)
    assert two == pytest.approx(one * 2, abs=0.01)


def test_budget_cap_enforced() -> None:
    # 12 scenes x 30s generative = $180 > default $100 budget
    scenes = [make_scene(VisualType.GENERATIVE, 30) for _ in range(12)]
    with pytest.raises(BudgetExceededError):
        enforce_budget(scenes)


def test_within_budget_returns_cost() -> None:
    cost = enforce_budget([make_scene(VisualType.BROLL, 10)])
    assert 0 < cost < 1
