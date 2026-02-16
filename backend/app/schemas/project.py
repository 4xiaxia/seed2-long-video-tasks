"""Project schemas."""

from datetime import datetime
from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    """Schema for creating a project."""

    name: str = Field(..., min_length=1, max_length=255, description="Project name")
    description: str | None = Field(None, description="Project description")

    model_config = {"json_schema_extra": {"example": {
        "name": "My Awesome Video Project",
        "description": "Converting long-form content into engaging shorts"
    }}}


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""

    name: str | None = Field(None, min_length=1, max_length=255, description="Project name")
    description: str | None = Field(None, description="Project description")

    model_config = {"json_schema_extra": {"example": {
        "name": "Updated Project Name",
        "description": "Updated description"
    }}}


class ProjectResponse(BaseModel):
    """Response schema for project data."""

    id: int = Field(..., description="Project ID")
    name: str = Field(..., description="Project name")
    description: str | None = Field(None, description="Project description")
    owner_id: int = Field(..., description="Owner user ID")
    created_at: datetime = Field(..., description="Project creation timestamp")
    updated_at: datetime = Field(..., description="Project last update timestamp")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {"example": {
            "id": 1,
            "name": "My Awesome Video Project",
            "description": "Converting long-form content into engaging shorts",
            "owner_id": 1,
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:30:00Z"
        }}
    }


class ProjectList(BaseModel):
    """Response schema for list of projects."""

    projects: list[ProjectResponse] = Field(..., description="List of projects")
    total: int = Field(..., description="Total number of projects")

    model_config = {"json_schema_extra": {"example": {
        "projects": [{
            "id": 1,
            "name": "Project 1",
            "description": "Description 1",
            "owner_id": 1,
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T10:30:00Z"
        }],
        "total": 1
    }}}
