"""Pipeline tasks: script → storyboard → [approval gate] → render scenes (parallel
chord) → assemble. Thin orchestration; logic in services."""
import os
import uuid

import structlog
from celery import chord

from app.core.config import settings
from app.core.exceptions import AppError
from app.core.llm_factory import get_llm
from app.db.repositories import ProjectRepository, SceneRepository
from app.db.session import db_session
from app.models.enums import ProjectStatus, SceneStatus, VisualType
from app.providers.factory import get_avatar, get_tts, get_visual
from app.providers.ffmpeg_util import run_ffmpeg
from app.services.assembler import assemble
from app.services.cost_estimator import estimate_cost_usd
from app.services.project_service import ProjectService
from app.services.script_service import ScriptService
from app.services.storyboard_service import StoryboardService
from app.workers.celery_app import celery_app

logger = structlog.get_logger(__name__)

RETRYABLE = (ConnectionError, TimeoutError)


def _media_path(*parts: str) -> str:
    path = os.path.join(settings.media_dir, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


@celery_app.task(bind=True, autoretry_for=RETRYABLE, retry_backoff=True, max_retries=3)
def prepare_project(self: object, project_id: str) -> None:
    """draft → (scripting) → storyboarding → pending_approval."""
    with db_session() as db:
        projects, scenes = ProjectRepository(db), SceneRepository(db)
        service = ProjectService(projects)
        project = service.get(uuid.UUID(project_id))
        if project.status != ProjectStatus.DRAFT:
            return  # idempotent

        try:
            if not project.script.strip():
                service.transition(project, ProjectStatus.SCRIPTING)
                project.script = ScriptService(get_llm()).write_script(project)
            service.transition(project, ProjectStatus.STORYBOARDING)
            built = StoryboardService(get_llm(), scenes).build(project)
            project.estimated_cost_usd = estimate_cost_usd(built)
            service.transition(project, ProjectStatus.PENDING_APPROVAL)
        except AppError as exc:
            project.status = ProjectStatus.FAILED
            project.error = str(exc)
            logger.warning("prepare.failed", project_id=project_id, error=str(exc))


@celery_app.task(bind=True, autoretry_for=RETRYABLE, retry_backoff=True, max_retries=2)
def render_scene(self: object, scene_id: str) -> str:
    """TTS narration → visual clip → mux. Returns scene_id for the chord."""
    with db_session() as db:
        scenes = SceneRepository(db)
        scene = scenes.get(uuid.UUID(scene_id))
        if scene is None or scene.status == SceneStatus.RENDERED:
            return scene_id  # idempotent
        scene.status = SceneStatus.RENDERING
        db.flush()
        base = str(scene.project_id)
        try:
            tts = get_tts().synthesize(
                scene.narration, _media_path(base, f"scene_{scene.index}_narration.mp3")
            )
            scene.duration_s = tts.duration_s  # actual timing drives captions

            visual_path = _media_path(base, f"scene_{scene.index}_visual.mp4")
            if scene.visual_type == VisualType.AVATAR:
                get_avatar().render_talking_head(tts.audio_path, tts.duration_s, visual_path)
            else:
                get_visual(scene.visual_type).render(
                    scene.visual_prompt, tts.duration_s, visual_path
                )

            clip = _media_path(base, f"scene_{scene.index}.mp4")
            run_ffmpeg([
                "-i", visual_path, "-i", tts.audio_path,
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                "-shortest", clip,
            ])
            scene.clip_path = clip
            scene.status = SceneStatus.RENDERED
            logger.info("scene.rendered", scene_id=scene_id, duration=tts.duration_s)
        except AppError as exc:
            scene.status = SceneStatus.FAILED
            scene.error = str(exc)
            logger.warning("scene.failed", scene_id=scene_id, error=str(exc))
    return scene_id


@celery_app.task(bind=True)
def assemble_video(self: object, _scene_ids: list[str], project_id: str) -> None:
    """Chord callback: all scene tasks done → concat + captions, or mark failed."""
    with db_session() as db:
        projects, scenes = ProjectRepository(db), SceneRepository(db)
        service = ProjectService(projects)
        project = service.get(uuid.UUID(project_id))
        if not scenes.all_rendered(project.id):
            project.status = ProjectStatus.FAILED
            failed = [s.index for s in scenes.for_project(project.id)
                      if s.status == SceneStatus.FAILED]
            project.error = f"Scenes failed: {failed} — fix and retry"
            return
        service.transition(project, ProjectStatus.ASSEMBLING)
        try:
            final = assemble(
                scenes.for_project(project.id),
                work_dir=os.path.join(settings.media_dir, project_id, "out"),
            )
            project.final_video_path = os.path.relpath(final, settings.media_dir)
            service.transition(project, ProjectStatus.COMPLETED)
            logger.info("project.completed", project_id=project_id)
        except AppError as exc:
            project.status = ProjectStatus.FAILED
            project.error = str(exc)


def start_render(project_id: str, scene_ids: list[str]) -> None:
    """Approval handler calls this: parallel scene renders → assembly."""
    chord(render_scene.s(sid) for sid in scene_ids)(assemble_video.s(project_id))
