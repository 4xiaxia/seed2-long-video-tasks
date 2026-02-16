"""Scene model."""

from sqlalchemy import String, Integer, ForeignKey, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Scene(BaseModel):
    """Scene model for detected video scenes."""

    __tablename__ = "scenes"

    video_id: Mapped[int] = mapped_column(Integer, ForeignKey("videos.id"), nullable=False)
    scene_number: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[float] = mapped_column(Float, nullable=False)  # seconds
    end_time: Mapped[float] = mapped_column(Float, nullable=False)  # seconds
    thumbnail_path: Mapped[str | None] = mapped_column(String(512), nullable=True)

    # Relationships
    video = relationship("Video", back_populates="scenes")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Scene(id={self.id}, video_id={self.video_id}, scene={self.scene_number})>"
