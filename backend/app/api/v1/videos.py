"""Video routes."""

from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.video import Video
from app.schemas.video import VideoUploadInit, VideoUploadResponse, VideoStatus
from app.core.dependencies import get_current_active_user
from app.core.exceptions import NotFoundException, ForbiddenException
from app.services.storage_service import StorageService

router = APIRouter()
storage_service = StorageService()


@router.post("/{project_id}/upload", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)
async def initiate_video_upload(
    project_id: int,
    data: VideoUploadInit,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> VideoUploadResponse:
    """
    Initiate video upload with presigned URL.

    Args:
        project_id: Project ID
        data: Video upload initialization data
        current_user: Current authenticated user
        db: Database session

    Returns:
        Upload URL and video ID
    """
    # Verify project ownership
    stmt = select(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id != current_user.id:
        raise ForbiddenException("You don't have access to this project")

    # Create video record
    video = Video(
        project_id=project_id,
        filename=data.filename,
        file_path=f"projects/{project_id}/videos/{data.filename}",
        file_size=data.file_size,
        mime_type=data.mime_type,
    )

    db.add(video)
    await db.commit()
    await db.refresh(video)

    # Generate presigned upload URL
    upload_url, expires_at = storage_service.generate_presigned_upload_url(video.file_path)

    return VideoUploadResponse(
        video_id=video.id,
        upload_url=upload_url,
        expires_at=expires_at,
    )


@router.get("/{video_id}", response_model=VideoStatus)
async def get_video_status(
    video_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> VideoStatus:
    """
    Get video processing status.

    Args:
        video_id: Video ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Video status
    """
    stmt = select(Video).where(Video.id == video_id)
    result = await db.execute(stmt)
    video = result.scalar_one_or_none()

    if not video:
        raise NotFoundException("Video not found")

    # Verify access through project ownership
    project_stmt = select(Project).where(Project.id == video.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("You don't have access to this video")

    return VideoStatus.model_validate(video)


@router.post("/{video_id}/process", status_code=status.HTTP_202_ACCEPTED)
async def process_video(
    video_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, str]:
    """
    Start video processing (transcription and scene detection).

    Args:
        video_id: Video ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Processing status message
    """
    stmt = select(Video).where(Video.id == video_id)
    result = await db.execute(stmt)
    video = result.scalar_one_or_none()

    if not video:
        raise NotFoundException("Video not found")

    # Verify access through project ownership
    project_stmt = select(Project).where(Project.id == video.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("You don't have access to this video")

    # Queue video processing task
    from app.workers.video_tasks import process_video_task

    process_video_task.delay(video_id)

    return {"message": "Video processing started", "video_id": video_id}
