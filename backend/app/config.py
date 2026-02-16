"""Application configuration using Pydantic Settings."""

from typing import List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = Field(default="Long Video Backend API")
    app_version: str = Field(default="0.1.0")
    debug: bool = Field(default=False)
    environment: str = Field(default="production")
    log_level: str = Field(default="INFO")

    # API
    api_v1_prefix: str = Field(default="/api/v1")
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)

    # Security
    secret_key: str = Field(default="change-this-secret-key")
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30)
    refresh_token_expire_days: int = Field(default=7)

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/longvideo"
    )
    database_pool_size: int = Field(default=20)
    database_max_overflow: int = Field(default=10)

    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0")
    redis_cache_db: int = Field(default=1)

    # Celery
    celery_broker_url: str = Field(default="redis://localhost:6379/0")
    celery_result_backend: str = Field(default="redis://localhost:6379/1")
    celery_task_always_eager: bool = Field(default=False)

    # Storage (S3/MinIO)
    s3_endpoint_url: str = Field(default="http://localhost:9000")
    s3_access_key: str = Field(default="minioadmin")
    s3_secret_key: str = Field(default="minioadmin")
    s3_bucket_name: str = Field(default="longvideo")
    s3_region: str = Field(default="us-east-1")
    s3_use_ssl: bool = Field(default=False)

    # OpenAI
    openai_api_key: str = Field(default="")
    openai_model: str = Field(default="gpt-4-turbo-preview")
    openai_max_tokens: int = Field(default=4000)

    # Seedance 2.0 API
    seedance_api_url: str = Field(default="https://api.seedance.com/v2")
    seedance_api_key: str = Field(default="")
    seedance_webhook_secret: str = Field(default="")

    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"]
    )
    cors_allow_credentials: bool = Field(default=True)
    cors_allow_methods: List[str] = Field(default=["*"])
    cors_allow_headers: List[str] = Field(default=["*"])

    # File Upload
    max_upload_size: int = Field(default=5368709120)  # 5GB
    allowed_video_formats: List[str] = Field(
        default=["mp4", "mov", "avi", "mkv", "webm"]
    )

    # Processing
    whisper_model: str = Field(default="base")
    scene_detection_threshold: float = Field(default=27.0)
    max_concurrent_tasks: int = Field(default=4)

    # Export
    export_formats: List[str] = Field(default=["mp4", "mov", "webm"])
    export_presets: List[str] = Field(
        default=["1080p", "720p", "480p", "instagram", "tiktok", "youtube"]
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | List[str]) -> List[str]:
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.strip("[]").replace('"', "").split(",")]
        return v

    @field_validator("cors_allow_methods", mode="before")
    @classmethod
    def parse_cors_methods(cls, v: str | List[str]) -> List[str]:
        """Parse CORS methods from string or list."""
        if isinstance(v, str):
            return [method.strip() for method in v.strip("[]").replace('"', "").split(",")]
        return v

    @field_validator("cors_allow_headers", mode="before")
    @classmethod
    def parse_cors_headers(cls, v: str | List[str]) -> List[str]:
        """Parse CORS headers from string or list."""
        if isinstance(v, str):
            return [header.strip() for header in v.strip("[]").replace('"', "").split(",")]
        return v

    @field_validator("allowed_video_formats", mode="before")
    @classmethod
    def parse_video_formats(cls, v: str | List[str]) -> List[str]:
        """Parse video formats from string or list."""
        if isinstance(v, str):
            return [fmt.strip() for fmt in v.strip("[]").replace('"', "").split(",")]
        return v

    @field_validator("export_formats", mode="before")
    @classmethod
    def parse_export_formats(cls, v: str | List[str]) -> List[str]:
        """Parse export formats from string or list."""
        if isinstance(v, str):
            return [fmt.strip() for fmt in v.strip("[]").replace('"', "").split(",")]
        return v

    @field_validator("export_presets", mode="before")
    @classmethod
    def parse_export_presets(cls, v: str | List[str]) -> List[str]:
        """Parse export presets from string or list."""
        if isinstance(v, str):
            return [preset.strip() for preset in v.strip("[]").replace('"', "").split(",")]
        return v


# Create global settings instance
settings = Settings()
