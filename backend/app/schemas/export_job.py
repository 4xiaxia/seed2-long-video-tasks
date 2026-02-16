"""Export job schemas."""

from datetime import datetime
from pydantic import BaseModel, Field

from app.models.export_job import ExportStatus


class ExportRequest(BaseModel):
    """Schema for creating an export job."""

    composition_id: int = Field(..., description="Composition ID to export")
    format: str = Field(..., description="Export format (mp4, mov, webm)")
    preset: str = Field(..., description="Export preset (1080p, instagram, etc.)")
    settings: dict | None = Field(None, description="Custom export settings")

    model_config = {"json_schema_extra": {"example": {
        "composition_id": 1,
        "format": "mp4",
        "preset": "instagram",
        "settings": {
            "bitrate": "5M",
            "audio_codec": "aac"
        }
    }}}


class ExportStatusResponse(BaseModel):
    """Response schema for export job status."""

    id: int = Field(..., description="Export job ID")
    project_id: int = Field(..., description="Project ID")
    composition_id: int = Field(..., description="Composition ID")
    format: str = Field(..., description="Export format")
    preset: str = Field(..., description="Export preset")
    status: ExportStatus = Field(..., description="Export status")
    progress: float = Field(..., description="Progress percentage (0-100)")
    output_path: str | None = Field(None, description="Output file path")
    file_size: int | None = Field(None, description="File size in bytes")
    error_message: str | None = Field(None, description="Error message if failed")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {"example": {
            "id": 1,
            "project_id": 1,
            "composition_id": 1,
            "format": "mp4",
            "preset": "instagram",
            "status": "processing",
            "progress": 45.5,
            "output_path": None,
            "file_size": None,
            "error_message": None,
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:35:00Z"
        }}
    }


class ExportList(BaseModel):
    """Response schema for list of export jobs."""

    exports: list[ExportStatusResponse] = Field(..., description="List of export jobs")
    total: int = Field(..., description="Total number of export jobs")

    model_config = {"json_schema_extra": {"example": {
        "exports": [{
            "id": 1,
            "project_id": 1,
            "composition_id": 1,
            "format": "mp4",
            "preset": "instagram",
            "status": "completed",
            "progress": 100.0,
            "output_path": "exports/video_1.mp4",
            "file_size": 10485760,
            "error_message": None,
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:35:00Z"
        }],
        "total": 1
    }}}


class ExportDownloadResponse(BaseModel):
    """Response schema for export download URL."""

    download_url: str = Field(..., description="Presigned download URL")
    expires_at: datetime = Field(..., description="URL expiration time")

    model_config = {"json_schema_extra": {"example": {
        "download_url": "https://s3.example.com/download/...",
        "expires_at": "2024-01-15T11:30:00Z"
    }}}
