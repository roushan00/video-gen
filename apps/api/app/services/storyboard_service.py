"""Script → storyboard (LLM structured output) with server-side limit enforcement."""
import structlog

from app.core.config import settings
from app.core.llm import LlmClient
from app.db.repositories import SceneRepository
from app.models.enums import SceneStatus
from app.models.project import Project, Scene
from app.schemas.video import StoryboardResult

logger = structlog.get_logger(__name__)

SYSTEM = (
    "You are a video director. Split scripts into scenes for a hybrid renderer. "
    "visual_type rules: 'avatar' for direct-to-camera explanation (training, product "
    "detail), 'generative' for cinematic mood shots (openers, closers), 'broll' for "
    "real-world contexts (offices, hands, products). Scene narrations must concatenate "
    "to EXACTLY the input script — do not rewrite it. Visual prompts: concrete, "
    "filmable, one shot each."
)


class StoryboardService:
    def __init__(self, llm: LlmClient, scenes: SceneRepository) -> None:
        self._llm = llm
        self._scenes = scenes

    def build(self, project: Project) -> list[Scene]:
        result = self._llm.complete_structured(
            SYSTEM,
            f"Video type: {project.kind.value}. Max {settings.max_scenes} scenes, "
            f"max {settings.max_scene_seconds}s each.\nScript:\n{project.script}",
            StoryboardResult,
        )
        # Server-side enforcement — never trust LLM with limits
        scenes = result.scenes[: settings.max_scenes]
        self._scenes.delete_for_project(project.id)  # idempotent re-storyboard
        created: list[Scene] = []
        for i, s in enumerate(scenes):
            created.append(self._scenes.add(Scene(
                project_id=project.id, index=i,
                narration=s.narration, visual_type=s.visual_type,
                visual_prompt=s.visual_prompt,
                duration_s=min(s.duration_s, settings.max_scene_seconds),
                status=SceneStatus.PENDING,
            )))
        logger.info("storyboard.built", project_id=str(project.id), scenes=len(created))
        return created
