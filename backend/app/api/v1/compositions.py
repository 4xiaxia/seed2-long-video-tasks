"""Composition routes."""

from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.composition import Composition
from app.schemas.composition import CompositionCreate, CompositionResponse, TimelineUpdate
from app.core.dependencies import get_current_active_user
from app.core.exceptions import NotFoundException, ForbiddenException

router = APIRouter()


@router.post("/{project_id}", response_model=CompositionResponse, status_code=status.HTTP_201_CREATED)
async def create_composition(
    project_id: int,
    data: CompositionCreate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CompositionResponse:
    """Create new composition."""
    stmt = select(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    composition = Composition(
        project_id=project_id,
        name=data.name,
        duration=data.duration,
        timeline_data={"tracks": []},
    )

    db.add(composition)
    await db.commit()
    await db.refresh(composition)

    return CompositionResponse.model_validate(composition)


@router.get("/{composition_id}", response_model=CompositionResponse)
async def get_composition(
    composition_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CompositionResponse:
    """Get composition by ID."""
    stmt = select(Composition).where(Composition.id == composition_id)
    result = await db.execute(stmt)
    composition = result.scalar_one_or_none()

    if not composition:
        raise NotFoundException("Composition not found")

    project_stmt = select(Project).where(Project.id == composition.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    return CompositionResponse.model_validate(composition)


@router.patch("/{composition_id}", response_model=CompositionResponse)
async def update_composition(
    composition_id: int,
    data: TimelineUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CompositionResponse:
    """Update composition timeline."""
    stmt = select(Composition).where(Composition.id == composition_id)
    result = await db.execute(stmt)
    composition = result.scalar_one_or_none()

    if not composition:
        raise NotFoundException("Composition not found")

    project_stmt = select(Project).where(Project.id == composition.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    if data.name is not None:
        composition.name = data.name
    if data.duration is not None:
        composition.duration = data.duration
    if data.timeline_data is not None:
        composition.timeline_data = data.timeline_data

    await db.commit()
    await db.refresh(composition)

    return CompositionResponse.model_validate(composition)
