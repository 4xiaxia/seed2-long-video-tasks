"""Generation schemas."""

from datetime import datetime
from pydantic import BaseModel, Field

from app.models.generation import GenerationStatus, GenerationType


class BRollRequest(BaseModel):
    """Schema for B-roll generation request."""

    prompt: str = Field(..., min_length=1, description="Generation prompt")
    duration: float | None = Field(None, gt=0, description="Desired duration in seconds")
    style: str | None = Field(None, description="Visual style")
    parameters: dict | None = Field(None, description="Additional generation parameters")

    model_config = {"json_schema_extra": {"example": {
        "prompt": "A cinematic shot of a sunset over mountains",
        "duration": 5.0,
        "style": "cinematic",
        "parameters": {"aspect_ratio": "16:9"}
    }}}


class MultiShotRequest(BaseModel):
    """Schema for multi-shot generation request."""

    prompts: list[str] = Field(..., min_items=1, description="List of prompts for each shot")
    transitions: list[str] | None = Field(None, description="Transition types between shots")
    parameters: dict | None = Field(None, description="Additional generation parameters")

    model_config = {"json_schema_extra": {"example": {
        "prompts": [
            "Wide shot of a city skyline",
            "Close-up of busy street",
            "Aerial view of traffic"
        ],
        "transitions": ["fade", "cut"],
        "parameters": {"style": "documentary"}
    }}}


class GenerationResponse(BaseModel):
    """Response schema for generation job."""

    id: int = Field(..., description="Generation job ID")
    project_id: int = Field(..., description="Project ID")
    generation_type: GenerationType = Field(..., description="Generation type")
    prompt: str = Field(..., description="Generation prompt")
    status: GenerationStatus = Field(..., description="Generation status")
    external_job_id: str | None = Field(None, description="External job ID (Seedance)")
    result_url: str | None = Field(None, description="Result URL")
    error_message: str | None = Field(None, description="Error message if failed")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {"example": {
            "id": 1,
            "project_id": 1,
            "generation_type": "broll",
            "prompt": "A cinematic shot of a sunset over mountains",
            "status": "processing",
            "external_job_id": "seedance_123456",
            "result_url": None,
            "error_message": None,
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:35:00Z"
        }}
    }


class GenerationList(BaseModel):
    """Response schema for list of generations."""

    generations: list[GenerationResponse] = Field(..., description="List of generation jobs")
    total: int = Field(..., description="Total number of generations")

    model_config = {"json_schema_extra": {"example": {
        "generations": [{
            "id": 1,
            "project_id": 1,
            "generation_type": "broll",
            "prompt": "A cinematic shot",
            "status": "completed",
            "external_job_id": "seedance_123456",
            "result_url": "https://...",
            "error_message": None,
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:35:00Z"
        }],
        "total": 1
    }}}
