"""User schemas."""

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

from app.models.user import SubscriptionTier


class UserBase(BaseModel):
    """Base user schema."""

    email: EmailStr = Field(..., description="User email address")
    full_name: str | None = Field(None, description="User full name")


class UserResponse(UserBase):
    """Response schema for user data."""

    id: int = Field(..., description="User ID")
    is_active: bool = Field(..., description="Whether user is active")
    subscription_tier: SubscriptionTier = Field(..., description="User subscription tier")
    created_at: datetime = Field(..., description="Account creation timestamp")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {"example": {
            "id": 1,
            "email": "user@example.com",
            "full_name": "John Doe",
            "is_active": True,
            "subscription_tier": "free",
            "created_at": "2024-01-15T10:30:00Z"
        }}
    }


class UserUpdate(BaseModel):
    """Schema for updating user data."""

    full_name: str | None = Field(None, description="User full name")
    email: EmailStr | None = Field(None, description="User email address")

    model_config = {"json_schema_extra": {"example": {
        "full_name": "John Smith",
        "email": "john.smith@example.com"
    }}}
