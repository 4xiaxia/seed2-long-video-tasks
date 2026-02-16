"""Asset model."""

from enum import Enum
from sqlalchemy import String, Integer, ForeignKey, Float, Enum as SQLEnum, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class AssetType(str, Enum):
    """Asset types."""

    FRAME = "frame"
    AUDIO = "audio"
    BROLL = "broll"
    OVERLAY = "overlay"


class Asset(BaseModel):
    """Asset model for extracted and generated media assets."""

    __tablename__ = "assets"

    project_id: Mapped[int] = mapped_column(Integer, ForeignKey("projects.id"), nullable=False)
    asset_type: Mapped[AssetType] = mapped_column(SQLEnum(AssetType), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)  # bytes
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    duration: Mapped[float | None] = mapped_column(Float, nullable=True)  # seconds (for video/audio)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)  # for images/videos
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)  # for images/videos
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)
    source_video_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("videos.id"), nullable=True)
    source_timestamp: Mapped[float | None] = mapped_column(Float, nullable=True)  # seconds

    # Relationships
    project = relationship("Project", back_populates="assets")
    source_video = relationship("Video")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Asset(id={self.id}, type={self.asset_type}, path={self.file_path})>"
