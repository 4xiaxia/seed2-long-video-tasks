"""Script schemas."""

from datetime import datetime
from pydantic import BaseModel, Field


class ScriptGenerate(BaseModel):
    """Schema for generating a script."""

    video_id: int | None = Field(None, description="Source video ID")
    transcript_text: str | None = Field(None, description="Source transcript text")
    style: str | None = Field(None, description="Script style (e.g., casual, professional)")
    target_duration: int | None = Field(None, gt=0, description="Target duration in seconds")

    model_config = {"json_schema_extra": {"example": {
        "video_id": 1,
        "style": "casual",
        "target_duration": 60
    }}}


class HookResponse(BaseModel):
    """Response schema for hook suggestions."""

    hooks: list[str] = Field(..., description="List of hook suggestions")

    model_config = {"json_schema_extra": {"example": {
        "hooks": [
            "You won't believe what happens next...",
            "This one simple trick will change everything...",
            "The secret nobody talks about..."
        ]
    }}}


class ScriptUpdate(BaseModel):
    """Schema for updating a script."""

    title: str | None = Field(None, description="Script title")
    hook: str | None = Field(None, description="Script hook")
    body: str | None = Field(None, description="Script body")
    cta: str | None = Field(None, description="Call to action")

    model_config = {"json_schema_extra": {"example": {
        "title": "Amazing Video Title",
        "hook": "You won't believe this...",
        "body": "Here's the main content...",
        "cta": "Subscribe for more!"
    }}}


class ScriptResponse(BaseModel):
    """Response schema for script data."""

    id: int = Field(..., description="Script ID")
    project_id: int = Field(..., description="Project ID")
    title: str = Field(..., description="Script title")
    hook: str = Field(..., description="Script hook")
    body: str = Field(..., description="Script body")
    cta: str = Field(..., description="Call to action")
    metadata: dict | None = Field(None, description="Additional metadata")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {"example": {
            "id": 1,
            "project_id": 1,
            "title": "Amazing Video Title",
            "hook": "You won't believe this...",
            "body": "Here's the main content that will engage viewers...",
            "cta": "Subscribe for more amazing content!",
            "metadata": {"style": "casual", "target_duration": 60},
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:30:00Z"
        }}
    }
