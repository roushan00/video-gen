"""Render cost estimate — shown at the approval gate, enforces the budget cap."""
from app.core.config import settings
from app.core.exceptions import BudgetExceededError
from app.models.enums import VisualType
from app.models.project import Scene

RATES_PER_S = {
    VisualType.AVATAR: settings.rate_avatar_per_s,
    VisualType.GENERATIVE: settings.rate_generative_per_s,
    VisualType.BROLL: settings.rate_broll_per_s,
}


def estimate_cost_usd(scenes: list[Scene]) -> float:
    total = 0.0
    for scene in scenes:
        total += RATES_PER_S[scene.visual_type] * scene.duration_s
        total += settings.rate_tts_per_char * len(scene.narration)
    return round(total, 2)


def enforce_budget(scenes: list[Scene]) -> float:
    cost = estimate_cost_usd(scenes)
    if cost > settings.project_budget_usd:
        raise BudgetExceededError(
            f"Estimated ${cost:.2f} exceeds budget ${settings.project_budget_usd:.2f} — "
            "shorten scenes or switch generative scenes to b-roll"
        )
    return cost
