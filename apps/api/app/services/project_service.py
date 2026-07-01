"""Project lifecycle + state machine enforcement."""
import uuid

from app.core.exceptions import InvalidTransitionError, NotFoundError
from app.db.repositories import ProjectRepository
from app.models.enums import PROJECT_TRANSITIONS, ProjectStatus
from app.models.project import Project


class ProjectService:
    def __init__(self, projects: ProjectRepository) -> None:
        self._projects = projects

    def get(self, project_id: uuid.UUID) -> Project:
        project = self._projects.get(project_id)
        if project is None:
            raise NotFoundError("Project not found")
        return project

    def transition(self, project: Project, to_status: ProjectStatus) -> Project:
        if to_status not in PROJECT_TRANSITIONS[project.status] and project.status != to_status:
            raise InvalidTransitionError(
                f"Cannot move project from {project.status.value} to {to_status.value}"
            )
        project.status = to_status
        return project
