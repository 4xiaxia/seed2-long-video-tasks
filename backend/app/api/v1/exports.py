"""Export routes."""

from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.composition import Composition
from app.models.export_job import ExportJob
from app.schemas.export_job import ExportRequest, ExportStatusResponse, ExportList, ExportDownloadResponse
from app.core.dependencies import get_current_active_user
from app.core.exceptions import NotFoundException, ForbiddenException
from app.services.storage_service import StorageService

router = APIRouter()
storage_service = StorageService()


@router.post("", response_model=ExportStatusResponse, status_code=status.HTTP_201_CREATED)
async def create_export(
    data: ExportRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ExportStatusResponse:
    """Create export job."""
    stmt = select(Composition).where(Composition.id == data.composition_id)
    result = await db.execute(stmt)
    composition = result.scalar_one_or_none()

    if not composition:
        raise NotFoundException("Composition not found")

    project_stmt = select(Project).where(Project.id == composition.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    export_job = ExportJob(
        project_id=composition.project_id,
        composition_id=data.composition_id,
        format=data.format,
        preset=data.preset,
        settings=data.settings,
    )

    db.add(export_job)
    await db.commit()
    await db.refresh(export_job)

    # Queue export task
    from app.workers.export_tasks import render_export_task

    render_export_task.delay(export_job.id)

    return ExportStatusResponse.model_validate(export_job)


@router.get("/{export_id}", response_model=ExportStatusResponse)
async def get_export_status(
    export_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ExportStatusResponse:
    """Get export job status."""
    stmt = select(ExportJob).where(ExportJob.id == export_id)
    result = await db.execute(stmt)
    export_job = result.scalar_one_or_none()

    if not export_job:
        raise NotFoundException("Export job not found")

    project_stmt = select(Project).where(Project.id == export_job.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    return ExportStatusResponse.model_validate(export_job)


@router.get("/{export_id}/download", response_model=ExportDownloadResponse)
async def get_export_download_url(
    export_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ExportDownloadResponse:
    """Get download URL for completed export."""
    stmt = select(ExportJob).where(ExportJob.id == export_id)
    result = await db.execute(stmt)
    export_job = result.scalar_one_or_none()

    if not export_job:
        raise NotFoundException("Export job not found")

    project_stmt = select(Project).where(Project.id == export_job.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    if not export_job.output_path:
        raise NotFoundException("Export not yet completed")

    download_url, expires_at = storage_service.generate_presigned_download_url(
        export_job.output_path
    )

    return ExportDownloadResponse(download_url=download_url, expires_at=expires_at)


@router.get("/project/{project_id}", response_model=ExportList)
async def list_exports(
    project_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
) -> ExportList:
    """List project exports."""
    stmt = select(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    exports_stmt = (
        select(ExportJob)
        .where(ExportJob.project_id == project_id)
        .offset(skip)
        .limit(limit)
        .order_by(ExportJob.created_at.desc())
    )
    exports_result = await db.execute(exports_stmt)
    exports = exports_result.scalars().all()

    count_stmt = select(ExportJob).where(ExportJob.project_id == project_id)
    count_result = await db.execute(count_stmt)
    total = len(count_result.scalars().all())

    return ExportList(
        exports=[ExportStatusResponse.model_validate(e) for e in exports],
        total=total,
    )
