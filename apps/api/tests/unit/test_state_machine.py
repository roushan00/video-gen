from unittest.mock import MagicMock

import pytest

from app.core.exceptions import InvalidTransitionError
from app.models.enums import ProjectStatus
from app.services.project_service import ProjectService


def make_project(status: ProjectStatus) -> MagicMock:
    project = MagicMock()
    project.status = status
    return project


def service() -> ProjectService:
    return ProjectService(MagicMock())


def test_approval_gate_blocks_render_from_draft() -> None:
    with pytest.raises(InvalidTransitionError):
        service().transition(make_project(ProjectStatus.DRAFT), ProjectStatus.RENDERING)


def test_pending_approval_can_start_rendering() -> None:
    project = make_project(ProjectStatus.PENDING_APPROVAL)
    service().transition(project, ProjectStatus.RENDERING)
    assert project.status == ProjectStatus.RENDERING


def test_failed_can_retry_rendering() -> None:
    project = make_project(ProjectStatus.FAILED)
    service().transition(project, ProjectStatus.RENDERING)
    assert project.status == ProjectStatus.RENDERING


def test_completed_is_terminal() -> None:
    with pytest.raises(InvalidTransitionError):
        service().transition(make_project(ProjectStatus.COMPLETED), ProjectStatus.RENDERING)
