"""Asset schemas."""

from datetime import datetime
from pydantic import BaseModel, Field

from app.models.asset import AssetType


class AssetResponse(BaseModel):
    """Response schema for asset data."""

    id: int = Field(..., description="Asset ID")
    project_id: int = Field(..., description="Project ID")
    asset_type: AssetType = Field(..., description="Asset type")
    file_path: str = Field(..., description="File path")
    file_size: int = Field(..., description="File size in bytes")
    mime_type: str = Field(..., description="MIME type")
    duration: float | None = Field(None, description="Duration in seconds (for video/audio)")
    width: int | None = Field(None, description="Width (for images/videos)")
    height: int | None = Field(None, description="Height (for images/videos)")
    tags: list[str] | None = Field(None, description="Asset tags")
    source_video_id: int | None = Field(None, description="Source video ID")
    source_timestamp: float | None = Field(None, description="Source timestamp in seconds")
    created_at: datetime = Field(..., description="Creation timestamp")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {"example": {
            "id": 1,
            "project_id": 1,
            "asset_type": "frame",
            "file_path": "projects/1/assets/frame_001.jpg",
            "file_size": 524288,
            "mime_type": "image/jpeg",
            "duration": None,
            "width": 1920,
            "height": 1080,
            "tags": ["landscape", "outdoor"],
            "source_video_id": 1,
            "source_timestamp": 10.5,
            "created_at": "2024-01-15T10:30:00Z"
        }}
    }


class AssetList(BaseModel):
    """Response schema for list of assets."""

    assets: list[AssetResponse] = Field(..., description="List of assets")
    total: int = Field(..., description="Total number of assets")

    model_config = {"json_schema_extra": {"example": {
        "assets": [{
            "id": 1,
            "project_id": 1,
            "asset_type": "frame",
            "file_path": "projects/1/assets/frame_001.jpg",
            "file_size": 524288,
            "mime_type": "image/jpeg",
            "duration": None,
            "width": 1920,
            "height": 1080,
            "tags": ["landscape"],
            "source_video_id": 1,
            "source_timestamp": 10.5,
            "created_at": "2024-01-15T10:30:00Z"
        }],
        "total": 1
    }}}


class AssetTagUpdate(BaseModel):
    """Schema for updating asset tags."""

    tags: list[str] = Field(..., description="Updated tags")

    model_config = {"json_schema_extra": {"example": {
        "tags": ["landscape", "outdoor", "sunset"]
    }}}


class FrameExtractionRequest(BaseModel):
    """Schema for frame extraction request."""

    video_id: int = Field(..., description="Video ID")
    timestamps: list[float] = Field(..., description="Timestamps to extract (in seconds)")

    model_config = {"json_schema_extra": {"example": {
        "video_id": 1,
        "timestamps": [5.0, 10.5, 15.0, 30.0]
    }}}


class AudioExtractionRequest(BaseModel):
    """Schema for audio extraction request."""

    video_id: int = Field(..., description="Video ID")
    start_time: float | None = Field(None, description="Start time in seconds")
    end_time: float | None = Field(None, description="End time in seconds")

    model_config = {"json_schema_extra": {"example": {
        "video_id": 1,
        "start_time": 10.0,
        "end_time": 30.0
    }}}
