"""Data access layer."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import SceneStatus
from app.models.project import Project, Scene


class ProjectRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def get(self, project_id: uuid.UUID) -> Project | None:
        return self._db.get(Project, project_id)

    def list_recent(self, limit: int = 100) -> list[Project]:
        return list(
            self._db.scalars(select(Project).order_by(Project.created_at.desc()).limit(limit))
        )

    def add(self, project: Project) -> Project:
        self._db.add(project)
        self._db.flush()
        return project


class SceneRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def get(self, scene_id: uuid.UUID) -> Scene | None:
        return self._db.get(Scene, scene_id)

    def for_project(self, project_id: uuid.UUID) -> list[Scene]:
        return list(
            self._db.scalars(
                select(Scene).where(Scene.project_id == project_id).order_by(Scene.index)
            )
        )

    def add(self, scene: Scene) -> Scene:
        self._db.add(scene)
        self._db.flush()
        return scene

    def delete_for_project(self, project_id: uuid.UUID) -> None:
        for scene in self.for_project(project_id):
            self._db.delete(scene)
        self._db.flush()

    def all_rendered(self, project_id: uuid.UUID) -> bool:
        scenes = self.for_project(project_id)
        return bool(scenes) and all(s.status == SceneStatus.RENDERED for s in scenes)
