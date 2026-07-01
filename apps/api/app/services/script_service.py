"""Brief → script (LLM). Skipped entirely when the user supplies a script."""
from app.core.config import settings
from app.core.llm import LlmClient
from app.models.project import Project
from app.schemas.video import ScriptResult

SYSTEM = (
    "You are a senior video copywriter. Write narration scripts that are concrete, "
    "vivid, and time-bound. No camera directions, no scene labels — narration text only."
)


class ScriptService:
    def __init__(self, llm: LlmClient) -> None:
        self._llm = llm

    def write_script(self, project: Project) -> str:
        words_budget = int(project.target_duration_s * 2.6)
        result = self._llm.complete_structured(
            SYSTEM,
            f"Video type: {project.kind.value}\n"
            f"Target length: {project.target_duration_s}s (~{words_budget} words)\n"
            f"Brief:\n{project.brief}\n\n"
            "Write the full narration script.",
            ScriptResult,
        )
        return result.script


class FakeScriptLlm:
    """Deterministic canned outputs — keyless local runs. Duck-types LlmClient."""

    def complete(self, system: str, user: str) -> str:
        return "placeholder"

    def complete_structured(self, system: str, user: str, schema):  # type: ignore[no-untyped-def]
        from app.schemas.video import StoryboardResult

        if schema is ScriptResult:
            return ScriptResult(script=(
                "Meet the product that changes how your team works. "
                "Every day, hours vanish into manual busywork that nobody enjoys. "
                "Our platform automates the repetitive parts, so your people focus on judgment. "
                "Teams who switched report saving ten hours per person, every week. "
                "Start your free trial today and see the difference by Friday."
            ))
        if schema is StoryboardResult:
            from app.models.enums import VisualType
            from app.schemas.video import StoryboardScene

            return StoryboardResult(scenes=[
                StoryboardScene(
                    narration="Meet the product that changes how your team works.",
                    visual_type=VisualType.GENERATIVE,
                    visual_prompt="Sweeping aerial shot of a modern office at sunrise",
                    duration_s=5,
                ),
                StoryboardScene(
                    narration="Every day, hours vanish into manual busywork that nobody enjoys.",
                    visual_type=VisualType.BROLL,
                    visual_prompt="Frustrated worker buried in spreadsheets and sticky notes",
                    duration_s=6,
                ),
                StoryboardScene(
                    narration="Our platform automates the repetitive parts, so your people focus on judgment.",
                    visual_type=VisualType.AVATAR,
                    visual_prompt="Presenter explains the product confidently",
                    duration_s=7,
                ),
                StoryboardScene(
                    narration="Start your free trial today and see the difference by Friday.",
                    visual_type=VisualType.GENERATIVE,
                    visual_prompt="Product logo reveal with call to action button",
                    duration_s=5,
                ),
            ])
        raise ValueError(f"FakeScriptLlm has no canned output for {schema}")
