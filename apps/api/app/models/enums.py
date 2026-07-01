"""Single source of truth for pipeline states."""
import enum


class ProjectStatus(str, enum.Enum):
    DRAFT = "draft"
    SCRIPTING = "scripting"
    STORYBOARDING = "storyboarding"
    PENDING_APPROVAL = "pending_approval"
    RENDERING = "rendering"
    ASSEMBLING = "assembling"
    COMPLETED = "completed"
    FAILED = "failed"


PROJECT_TRANSITIONS: dict[ProjectStatus, set[ProjectStatus]] = {
    ProjectStatus.DRAFT: {ProjectStatus.SCRIPTING, ProjectStatus.STORYBOARDING},
    ProjectStatus.SCRIPTING: {ProjectStatus.STORYBOARDING, ProjectStatus.FAILED},
    ProjectStatus.STORYBOARDING: {ProjectStatus.PENDING_APPROVAL, ProjectStatus.FAILED},
    ProjectStatus.PENDING_APPROVAL: {ProjectStatus.RENDERING, ProjectStatus.STORYBOARDING},
    ProjectStatus.RENDERING: {ProjectStatus.ASSEMBLING, ProjectStatus.FAILED},
    ProjectStatus.ASSEMBLING: {ProjectStatus.COMPLETED, ProjectStatus.FAILED},
    ProjectStatus.COMPLETED: set(),
    ProjectStatus.FAILED: {ProjectStatus.RENDERING},  # retry failed scenes
}


class VideoKind(str, enum.Enum):
    MARKETING = "marketing"
    TRAINING = "training"


class VisualType(str, enum.Enum):
    AVATAR = "avatar"          # talking head (HeyGen-style)
    GENERATIVE = "generative"  # text-to-video (Runway-style)
    BROLL = "broll"            # stock footage + narration


class SceneStatus(str, enum.Enum):
    PENDING = "pending"
    RENDERING = "rendering"
    RENDERED = "rendered"
    FAILED = "failed"
