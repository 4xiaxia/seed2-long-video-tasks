"""Generation model for Seedance jobs."""

from enum import Enum
from sqlalchemy import String, Integer, ForeignKey, Text, JSON, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class GenerationStatus(str, Enum):
    """Generation job status."""

    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class GenerationType(str, Enum):
    """Generation types."""

    BROLL = "broll"
    MULTISHOT = "multishot"


class Generation(BaseModel):
    """Generation model for Seedance 2.0 generation jobs."""

    __tablename__ = "generations"

    project_id: Mapped[int] = mapped_column(Integer, ForeignKey("projects.id"), nullable=False)
    generation_type: Mapped[GenerationType] = mapped_column(
        SQLEnum(GenerationType), nullable=False
    )
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    parameters: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # Generation parameters
    status: Mapped[GenerationStatus] = mapped_column(
        SQLEnum(GenerationStatus), default=GenerationStatus.PENDING, nullable=False
    )
    external_job_id: Mapped[str | None] = mapped_column(String(255), nullable=True)  # Seedance job ID
    result_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Relationships
    project = relationship("Project")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Generation(id={self.id}, type={self.generation_type}, status={self.status})>"
