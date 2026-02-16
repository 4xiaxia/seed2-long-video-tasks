"""Export job model."""

from enum import Enum
from sqlalchemy import String, Integer, ForeignKey, Text, JSON, Enum as SQLEnum, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class ExportStatus(str, Enum):
    """Export job status."""

    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ExportJob(BaseModel):
    """Export job model for rendering final videos."""

    __tablename__ = "export_jobs"

    project_id: Mapped[int] = mapped_column(Integer, ForeignKey("projects.id"), nullable=False)
    composition_id: Mapped[int] = mapped_column(Integer, ForeignKey("compositions.id"), nullable=False)
    format: Mapped[str] = mapped_column(String(50), nullable=False)  # mp4, mov, webm
    preset: Mapped[str] = mapped_column(String(50), nullable=False)  # 1080p, instagram, etc.
    settings: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # Custom export settings
    status: Mapped[ExportStatus] = mapped_column(
        SQLEnum(ExportStatus), default=ExportStatus.PENDING, nullable=False
    )
    progress: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # 0-100
    output_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    file_size: Mapped[int | None] = mapped_column(Integer, nullable=True)  # bytes
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="export_jobs")
    composition = relationship("Composition")

    def __repr__(self) -> str:
        """String representation."""
        return f"<ExportJob(id={self.id}, format={self.format}, status={self.status})>"
