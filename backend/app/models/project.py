"""Project model."""

from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Project(BaseModel):
    """Project model for organizing videos and outputs."""

    __tablename__ = "projects"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

    # Relationships
    owner = relationship("User", back_populates="projects")
    videos = relationship("Video", back_populates="project", cascade="all, delete-orphan")
    assets = relationship("Asset", back_populates="project", cascade="all, delete-orphan")
    compositions = relationship(
        "Composition", back_populates="project", cascade="all, delete-orphan"
    )
    export_jobs = relationship("ExportJob", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Project(id={self.id}, name={self.name})>"
