"""Composition model."""

from sqlalchemy import String, Integer, ForeignKey, JSON, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Composition(BaseModel):
    """Composition model for timeline compositions."""

    __tablename__ = "compositions"

    project_id: Mapped[int] = mapped_column(Integer, ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    duration: Mapped[float] = mapped_column(Float, nullable=False)  # seconds
    timeline_data: Mapped[dict] = mapped_column(
        JSON, nullable=False
    )  # Complete timeline with tracks, clips, effects
    preview_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    # Relationships
    project = relationship("Project", back_populates="compositions")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Composition(id={self.id}, name={self.name})>"
