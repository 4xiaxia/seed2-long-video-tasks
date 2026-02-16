"""Video model."""

from enum import Enum
from sqlalchemy import String, Integer, ForeignKey, Float, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class ProcessingStatus(str, Enum):
    """Video processing status."""

    PENDING = "pending"
    UPLOADING = "uploading"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Video(BaseModel):
    """Video model for uploaded source videos."""

    __tablename__ = "videos"

    project_id: Mapped[int] = mapped_column(Integer, ForeignKey("projects.id"), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)  # bytes
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    duration: Mapped[float | None] = mapped_column(Float, nullable=True)  # seconds
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fps: Mapped[float | None] = mapped_column(Float, nullable=True)
    processing_status: Mapped[ProcessingStatus] = mapped_column(
        SQLEnum(ProcessingStatus), default=ProcessingStatus.PENDING, nullable=False
    )
    error_message: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    # Relationships
    project = relationship("Project", back_populates="videos")
    transcript = relationship(
        "Transcript", back_populates="video", uselist=False, cascade="all, delete-orphan"
    )
    scenes = relationship("Scene", back_populates="video", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Video(id={self.id}, filename={self.filename}, status={self.processing_status})>"
