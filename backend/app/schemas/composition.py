"""Composition schemas."""

from datetime import datetime
from pydantic import BaseModel, Field


class TimelineTrack(BaseModel):
    """Schema for timeline track."""

    id: str = Field(..., description="Track ID")
    type: str = Field(..., description="Track type (video, audio, text)")
    clips: list[dict] = Field(..., description="List of clips in track")


class TimelineUpdate(BaseModel):
    """Schema for updating timeline composition."""

    name: str | None = Field(None, description="Composition name")
    duration: float | None = Field(None, gt=0, description="Total duration in seconds")
    timeline_data: dict | None = Field(None, description="Complete timeline data")

    model_config = {"json_schema_extra": {"example": {
        "name": "My Short Video",
        "duration": 60.0,
        "timeline_data": {
            "tracks": [
                {
                    "id": "video_1",
                    "type": "video",
                    "clips": [
                        {
                            "id": "clip_1",
                            "asset_id": 1,
                            "start": 0.0,
                            "end": 5.0,
                            "trim_start": 0.0,
                            "trim_end": 5.0
                        }
                    ]
                }
            ]
        }
    }}}


class CompositionResponse(BaseModel):
    """Response schema for composition data."""

    id: int = Field(..., description="Composition ID")
    project_id: int = Field(..., description="Project ID")
    name: str = Field(..., description="Composition name")
    duration: float = Field(..., description="Total duration in seconds")
    timeline_data: dict = Field(..., description="Complete timeline data")
    preview_url: str | None = Field(None, description="Preview video URL")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {"example": {
            "id": 1,
            "project_id": 1,
            "name": "My Short Video",
            "duration": 60.0,
            "timeline_data": {
                "tracks": [
                    {
                        "id": "video_1",
                        "type": "video",
                        "clips": []
                    }
                ]
            },
            "preview_url": "https://...",
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:30:00Z"
        }}
    }


class CompositionCreate(BaseModel):
    """Schema for creating a composition."""

    name: str = Field(..., min_length=1, description="Composition name")
    duration: float = Field(default=60.0, gt=0, description="Initial duration in seconds")

    model_config = {"json_schema_extra": {"example": {
        "name": "My Short Video",
        "duration": 60.0
    }}}
