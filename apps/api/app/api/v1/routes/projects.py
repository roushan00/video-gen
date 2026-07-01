import uuid

from fastapi import APIRouter, status

from app.api.deps import DbSession, ProjectRepoDep, ProjectServiceDep, SceneRepoDep
from app.models.enums import ProjectStatus, SceneStatus
from app.models.project import Project
from app.schemas.video import ProjectCreate, ProjectOut, SceneEdit, SceneOut
from app.services.cost_estimator import enforce_budget, estimate_cost_usd
from app.workers.tasks import prepare_project, render_scene, start_render

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectOut, status_code=status.HTTP_202_ACCEPTED)
def create_project(data: ProjectCreate, repo: ProjectRepoDep, db: DbSession) -> ProjectOut:
    """Create from brief or script; scripting+storyboarding run async."""
    project = repo.add(Project(**data.model_dump()))
    db.commit()
    prepare_project.delay(str(project.id))
    return ProjectOut.model_validate(project)


@router.get("", response_model=list[ProjectOut])
def list_projects(repo: ProjectRepoDep) -> list[ProjectOut]:
    return [ProjectOut.model_validate(p) for p in repo.list_recent()]


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: uuid.UUID, service: ProjectServiceDep) -> ProjectOut:
    return ProjectOut.model_validate(service.get(project_id))


@router.get("/{project_id}/scenes", response_model=list[SceneOut])
def get_scenes(project_id: uuid.UUID, scenes: SceneRepoDep) -> list[SceneOut]:
    return [SceneOut.model_validate(s) for s in scenes.for_project(project_id)]


@router.patch("/{project_id}/scenes/{scene_id}", response_model=SceneOut)
def edit_scene(
    project_id: uuid.UUID, scene_id: uuid.UUID, edits: SceneEdit,
    service: ProjectServiceDep, scenes: SceneRepoDep, db: DbSession,
) -> SceneOut:
    """Storyboard edits — only while pending approval (renders are immutable)."""
    project = service.get(project_id)
    service.transition(project, ProjectStatus.PENDING_APPROVAL)  # validates current state
    scene = next((s for s in scenes.for_project(project_id) if s.id == scene_id), None)
    if scene is None:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Scene not found")
    for field, value in edits.model_dump(exclude_none=True).items():
        setattr(scene, field, value)
    project.estimated_cost_usd = estimate_cost_usd(scenes.for_project(project_id))
    db.commit()
    return SceneOut.model_validate(scene)


@router.post("/{project_id}/approve", response_model=ProjectOut)
def approve_storyboard(
    project_id: uuid.UUID, service: ProjectServiceDep, scenes: SceneRepoDep, db: DbSession
) -> ProjectOut:
    """THE gate: budget enforced here; render spend starts after this commit."""
    project = service.get(project_id)
    project_scenes = scenes.for_project(project_id)
    project.estimated_cost_usd = enforce_budget(project_scenes)
    service.transition(project, ProjectStatus.RENDERING)
    db.commit()
    start_render(str(project_id), [str(s.id) for s in project_scenes])
    return ProjectOut.model_validate(project)


@router.post("/{project_id}/retry", response_model=ProjectOut)
def retry_failed_scenes(
    project_id: uuid.UUID, service: ProjectServiceDep, scenes: SceneRepoDep, db: DbSession
) -> ProjectOut:
    """Re-render ONLY failed scenes, then reassemble."""
    project = service.get(project_id)
    service.transition(project, ProjectStatus.RENDERING)
    failed = [s for s in scenes.for_project(project_id) if s.status == SceneStatus.FAILED]
    for scene in failed:
        scene.status = SceneStatus.PENDING
        scene.error = ""
    db.commit()
    start_render(str(project_id), [str(s.id) for s in failed])
    return ProjectOut.model_validate(project)
