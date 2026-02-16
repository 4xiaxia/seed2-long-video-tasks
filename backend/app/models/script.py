"""Script model."""

from sqlalchemy import String, Integer, ForeignKey, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Script(BaseModel):
    """Script model for generated short-form scripts."""

    __tablename__ = "scripts"

    project_id: Mapped[int] = mapped_column(Integer, ForeignKey("projects.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    hook: Mapped[str] = mapped_column(Text, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    cta: Mapped[str] = mapped_column(Text, nullable=False)
    metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # Additional metadata

    # Relationships
    project = relationship("Project")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Script(id={self.id}, title={self.title})>"
