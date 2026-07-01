import uuid

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TimestampedBase
from app.models.enums import ProjectStatus, SceneStatus, VideoKind, VisualType


class Project(TimestampedBase):
    __tablename__ = "projects"

    title: Mapped[str] = mapped_column(String(200))
    kind: Mapped[VideoKind]
    brief: Mapped[str] = mapped_column(Text, default="")
    script: Mapped[str] = mapped_column(Text, default="")
    target_duration_s: Mapped[int] = mapped_column(Integer, default=60)
    status: Mapped[ProjectStatus] = mapped_column(default=ProjectStatus.DRAFT, index=True)
    estimated_cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    final_video_path: Mapped[str] = mapped_column(String(500), default="")
    error: Mapped[str] = mapped_column(Text, default="")


class Scene(TimestampedBase):
    __tablename__ = "scenes"

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    index: Mapped[int] = mapped_column(Integer)
    narration: Mapped[str] = mapped_column(Text)
    visual_type: Mapped[VisualType]
    visual_prompt: Mapped[str] = mapped_column(Text, default="")
    duration_s: Mapped[float] = mapped_column(Float, default=5.0)  # actual after TTS
    status: Mapped[SceneStatus] = mapped_column(default=SceneStatus.PENDING, index=True)
    clip_path: Mapped[str] = mapped_column(String(500), default="")
    error: Mapped[str] = mapped_column(Text, default="")
