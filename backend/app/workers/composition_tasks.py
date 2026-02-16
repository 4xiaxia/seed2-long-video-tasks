"""Composition rendering Celery tasks."""

import logging
from celery import Task

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="app.workers.composition_tasks.render_preview")
def render_preview_task(self, composition_id: int) -> dict[str, str]:
    """
    Render composition preview.

    Args:
        composition_id: Composition ID

    Returns:
        Rendering result
    """
    logger.info(f"Rendering preview for composition {composition_id}")

    try:
        import asyncio
        from sqlalchemy import select
        from app.models.composition import Composition
        from app.database import AsyncSessionLocal

        async def render():
            async with AsyncSessionLocal() as db:
                # Get composition
                stmt = select(Composition).where(Composition.id == composition_id)
                result = await db.execute(stmt)
                composition = result.scalar_one_or_none()

                if not composition:
                    raise ValueError(f"Composition {composition_id} not found")

                # Simulate preview rendering
                # In production, use FFmpeg to render video
                preview_path = f"projects/{composition.project_id}/previews/comp_{composition_id}.mp4"
                composition.preview_url = preview_path

                await db.commit()

                return {"status": "completed", "composition_id": composition_id, "preview_url": preview_path}

        return asyncio.run(render())

    except Exception as e:
        logger.error(f"Failed to render preview {composition_id}: {e}")
        raise
