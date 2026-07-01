"""Composition root for request scope."""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.repositories import ProjectRepository, SceneRepository
from app.db.session import get_db
from app.services.project_service import ProjectService

DbSession = Annotated[Session, Depends(get_db)]


def get_project_service(db: DbSession) -> ProjectService:
    return ProjectService(ProjectRepository(db))


def get_project_repo(db: DbSession) -> ProjectRepository:
    return ProjectRepository(db)


def get_scene_repo(db: DbSession) -> SceneRepository:
    return SceneRepository(db)


ProjectServiceDep = Annotated[ProjectService, Depends(get_project_service)]
ProjectRepoDep = Annotated[ProjectRepository, Depends(get_project_repo)]
SceneRepoDep = Annotated[SceneRepository, Depends(get_scene_repo)]
