"""API + LLM structured-output schemas."""
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import ProjectStatus, SceneStatus, VideoKind, VisualType


# ---- API ----
class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    kind: VideoKind
    brief: str = ""                      # provide brief OR script
    script: str = ""
    target_duration_s: int = Field(default=60, ge=10, le=300)

    @model_validator(mode="after")
    def brief_or_script(self) -> "ProjectCreate":
        if not self.brief.strip() and not self.script.strip():
            raise ValueError("Provide a brief or a script")
        return self


class SceneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    index: int
    narration: str
    visual_type: VisualType
    visual_prompt: str
    duration_s: float
    status: SceneStatus
    clip_path: str
    error: str


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    title: str
    kind: VideoKind
    status: ProjectStatus
    script: str
    target_duration_s: int
    estimated_cost_usd: float
    final_video_path: str
    error: str
    created_at: datetime


class SceneEdit(BaseModel):
    narration: str | None = Field(default=None, min_length=1, max_length=2000)
    visual_type: VisualType | None = None
    visual_prompt: str | None = Field(default=None, max_length=1000)


# ---- LLM structured outputs ----
class ScriptResult(BaseModel):
    script: str = Field(min_length=50)


class StoryboardScene(BaseModel):
    narration: str = Field(min_length=5, max_length=2000)
    visual_type: VisualType
    visual_prompt: str = Field(min_length=5, max_length=1000)
    duration_s: float = Field(gt=0, le=30)


class StoryboardResult(BaseModel):
    scenes: list[StoryboardScene] = Field(min_length=1, max_length=12)
