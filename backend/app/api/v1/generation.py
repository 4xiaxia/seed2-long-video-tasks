"""Generation routes."""

from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.generation import Generation, GenerationType
from app.schemas.generation import BRollRequest, MultiShotRequest, GenerationResponse, GenerationList
from app.core.dependencies import get_current_active_user
from app.core.exceptions import NotFoundException, ForbiddenException
from app.services.seedance_service import SeedanceService

router = APIRouter()
seedance_service = SeedanceService()


@router.post("/{project_id}/broll", response_model=GenerationResponse, status_code=status.HTTP_201_CREATED)
async def generate_broll(
    project_id: int,
    data: BRollRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GenerationResponse:
    """Generate B-roll video."""
    stmt = select(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    # Call Seedance API
    seedance_result = await seedance_service.generate_broll(
        prompt=data.prompt,
        duration=data.duration,
        parameters=data.parameters,
    )

    # Create generation record
    generation = Generation(
        project_id=project_id,
        generation_type=GenerationType.BROLL,
        prompt=data.prompt,
        parameters=data.parameters,
        external_job_id=seedance_result.get("external_job_id"),
    )

    db.add(generation)
    await db.commit()
    await db.refresh(generation)

    return GenerationResponse.model_validate(generation)


@router.post("/{project_id}/multishot", response_model=GenerationResponse, status_code=status.HTTP_201_CREATED)
async def generate_multishot(
    project_id: int,
    data: MultiShotRequest,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GenerationResponse:
    """Generate multi-shot video."""
    stmt = select(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    # Call Seedance API
    prompt = " | ".join(data.prompts)
    seedance_result = await seedance_service.generate_multishot(
        prompts=data.prompts,
        transitions=data.transitions,
        parameters=data.parameters,
    )

    # Create generation record
    generation = Generation(
        project_id=project_id,
        generation_type=GenerationType.MULTISHOT,
        prompt=prompt,
        parameters=data.parameters,
        external_job_id=seedance_result.get("external_job_id"),
    )

    db.add(generation)
    await db.commit()
    await db.refresh(generation)

    return GenerationResponse.model_validate(generation)


@router.get("/{generation_id}", response_model=GenerationResponse)
async def get_generation_status(
    generation_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GenerationResponse:
    """Get generation status."""
    stmt = select(Generation).where(Generation.id == generation_id)
    result = await db.execute(stmt)
    generation = result.scalar_one_or_none()

    if not generation:
        raise NotFoundException("Generation not found")

    project_stmt = select(Project).where(Project.id == generation.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    return GenerationResponse.model_validate(generation)


@router.get("/project/{project_id}", response_model=GenerationList)
async def list_generations(
    project_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
) -> GenerationList:
    """List project generations."""
    stmt = select(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    gen_stmt = (
        select(Generation)
        .where(Generation.project_id == project_id)
        .offset(skip)
        .limit(limit)
        .order_by(Generation.created_at.desc())
    )
    gen_result = await db.execute(gen_stmt)
    generations = gen_result.scalars().all()

    count_stmt = select(Generation).where(Generation.project_id == project_id)
    count_result = await db.execute(count_stmt)
    total = len(count_result.scalars().all())

    return GenerationList(
        generations=[GenerationResponse.model_validate(g) for g in generations],
        total=total,
    )
