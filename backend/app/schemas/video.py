"""Video schemas."""

from datetime import datetime
from pydantic import BaseModel, Field

from app.models.video import ProcessingStatus


class VideoUploadInit(BaseModel):
    """Schema for initiating video upload."""

    filename: str = Field(..., description="Original filename")
    file_size: int = Field(..., gt=0, description="File size in bytes")
    mime_type: str = Field(..., description="MIME type")

    model_config = {"json_schema_extra": {"example": {
        "filename": "my_video.mp4",
        "file_size": 104857600,
        "mime_type": "video/mp4"
    }}}


class VideoUploadResponse(BaseModel):
    """Response schema for upload initiation."""

    video_id: int = Field(..., description="Video ID")
    upload_url: str = Field(..., description="Presigned upload URL")
    expires_at: datetime = Field(..., description="URL expiration time")

    model_config = {"json_schema_extra": {"example": {
        "video_id": 1,
        "upload_url": "https://s3.example.com/upload/...",
        "expires_at": "2024-01-15T11:30:00Z"
    }}}


class VideoStatus(BaseModel):
    """Schema for video processing status."""

    id: int = Field(..., description="Video ID")
    filename: str = Field(..., description="Original filename")
    processing_status: ProcessingStatus = Field(..., description="Processing status")
    duration: float | None = Field(None, description="Video duration in seconds")
    width: int | None = Field(None, description="Video width")
    height: int | None = Field(None, description="Video height")
    fps: float | None = Field(None, description="Video frame rate")
    error_message: str | None = Field(None, description="Error message if failed")
    created_at: datetime = Field(..., description="Upload timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {"example": {
            "id": 1,
            "filename": "my_video.mp4",
            "processing_status": "completed",
            "duration": 120.5,
            "width": 1920,
            "height": 1080,
            "fps": 30.0,
            "error_message": None,
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:35:00Z"
        }}
    }


class TranscriptSegment(BaseModel):
    """Schema for transcript segment."""

    id: int = Field(..., description="Segment ID")
    start: float = Field(..., description="Start time in seconds")
    end: float = Field(..., description="End time in seconds")
    text: str = Field(..., description="Transcribed text")


class SceneData(BaseModel):
    """Schema for scene data."""

    id: int = Field(..., description="Scene ID")
    scene_number: int = Field(..., description="Scene number")
    start_time: float = Field(..., description="Start time in seconds")
    end_time: float = Field(..., description="End time in seconds")
    thumbnail_url: str | None = Field(None, description="Thumbnail URL")


class VideoAnalysis(BaseModel):
    """Schema for complete video analysis results."""

    video_id: int = Field(..., description="Video ID")
    transcript: dict = Field(..., description="Full transcript data")
    scenes: list[SceneData] = Field(..., description="Detected scenes")
    metadata: dict | None = Field(None, description="Additional metadata")

    model_config = {"json_schema_extra": {"example": {
        "video_id": 1,
        "transcript": {
            "full_text": "Hello world...",
            "language": "en",
            "segments": []
        },
        "scenes": [{
            "id": 1,
            "scene_number": 1,
            "start_time": 0.0,
            "end_time": 5.5,
            "thumbnail_url": "https://..."
        }],
        "metadata": {}
    }}}
