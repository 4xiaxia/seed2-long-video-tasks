"""Asset routes."""

from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.asset import Asset
from app.schemas.asset import AssetResponse, AssetList
from app.core.dependencies import get_current_active_user
from app.core.exceptions import NotFoundException, ForbiddenException

router = APIRouter()


@router.get("/{project_id}", response_model=AssetList)
async def list_assets(
    project_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    asset_type: str | None = None,
    skip: int = 0,
    limit: int = 100,
) -> AssetList:
    """List project assets."""
    stmt = select(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    assets_stmt = select(Asset).where(Asset.project_id == project_id)
    if asset_type:
        assets_stmt = assets_stmt.where(Asset.asset_type == asset_type)
    assets_stmt = assets_stmt.offset(skip).limit(limit).order_by(Asset.created_at.desc())

    assets_result = await db.execute(assets_stmt)
    assets = assets_result.scalars().all()

    count_stmt = select(Asset).where(Asset.project_id == project_id)
    if asset_type:
        count_stmt = count_stmt.where(Asset.asset_type == asset_type)
    count_result = await db.execute(count_stmt)
    total = len(count_result.scalars().all())

    return AssetList(
        assets=[AssetResponse.model_validate(a) for a in assets],
        total=total,
    )


@router.get("/detail/{asset_id}", response_model=AssetResponse)
async def get_asset(
    asset_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AssetResponse:
    """Get asset by ID."""
    stmt = select(Asset).where(Asset.id == asset_id)
    result = await db.execute(stmt)
    asset = result.scalar_one_or_none()

    if not asset:
        raise NotFoundException("Asset not found")

    project_stmt = select(Project).where(Project.id == asset.project_id)
    project_result = await db.execute(project_stmt)
    project = project_result.scalar_one_or_none()

    if not project or project.owner_id != current_user.id:
        raise ForbiddenException("Access denied")

    return AssetResponse.model_validate(asset)
