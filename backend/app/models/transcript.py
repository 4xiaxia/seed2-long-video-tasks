"""Transcript model."""

from sqlalchemy import String, Integer, ForeignKey, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Transcript(BaseModel):
    """Transcript model for video transcriptions."""

    __tablename__ = "transcripts"

    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), unique=True, nullable=False
    )
    full_text: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str | None] = mapped_column(String(10), nullable=True)
    confidence: Mapped[float | None] = mapped_column(nullable=True)
    segments: Mapped[dict] = mapped_column(JSON, nullable=False)  # Array of segments with timing

    # Relationships
    video = relationship("Video", back_populates="transcript")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Transcript(id={self.id}, video_id={self.video_id})>"
