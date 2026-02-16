"""Script routes."""

from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.script import Script
from app.schemas.script import ScriptGenerate, ScriptResponse, ScriptUpdate, HookResponse
from app.core.dependencies import get_current_active_user
from app.core.exceptions import NotFoundException, ForbiddenException

router = APIRouter()


@router.post("/{project_id}/generate", response_model=ScriptResponse, status_code=status.HTTP_201_CREATED)
async def generate_script(
    project_id: int,
    data: ScriptGenerate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ScriptResponse:
    """Generate script from video content."""
    stmt = select(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    # Mock script generation
    script = Script(
        project_id=project_id,
        title="Generated Script",
        hook="This is an attention-grabbing hook...",
        body="Main content of the script...",
        cta="Subscribe and follow for more!",
        metadata={"style": data.style, "target_duration": data.target_duration},
    )

    db.add(script)
    await db.commit()
    await db.refresh(script)

    return ScriptResponse.model_validate(script)


@router.get("/{script_id}", response_model=ScriptResponse)
async def get_script(
    script_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ScriptResponse:
    """Get script by ID."""
    stmt = select(Script).where(Script.id == script_id)
    result = await db.execute(stmt)
    script = result.scalar_one_or_none()

    if not script:
        raise NotFoundException("Script not found")

    project_stmt = select(Project).where(Project.id == script.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    return ScriptResponse.model_validate(script)


@router.patch("/{script_id}", response_model=ScriptResponse)
async def update_script(
    script_id: int,
    data: ScriptUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ScriptResponse:
    """Update script."""
    stmt = select(Script).where(Script.id == script_id)
    result = await db.execute(stmt)
    script = result.scalar_one_or_none()

    if not script:
        raise NotFoundException("Script not found")

    project_stmt = select(Project).where(Project.id == script.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    if data.title is not None:
        script.title = data.title
    if data.hook is not None:
        script.hook = data.hook
    if data.body is not None:
        script.body = data.body
    if data.cta is not None:
        script.cta = data.cta

    await db.commit()
    await db.refresh(script)

    return ScriptResponse.model_validate(script)


@router.post("/hooks/generate", response_model=HookResponse)
async def generate_hooks(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> HookResponse:
    """Generate hook suggestions."""
    # Mock hook generation
    hooks = [
        "You won't believe what happens next...",
        "The truth nobody talks about...",
        "Here's what they don't want you to know...",
    ]
    return HookResponse(hooks=hooks)
