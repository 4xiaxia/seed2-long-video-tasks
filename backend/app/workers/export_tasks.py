"""Export rendering Celery tasks."""

import logging
from celery import Task

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="app.workers.export_tasks.render_export")
def render_export_task(self, export_id: int) -> dict[str, str]:
    """
    Render final export video.

    Args:
        export_id: Export job ID

    Returns:
        Export result
    """
    logger.info(f"Rendering export {export_id}")

    try:
        import asyncio
        from sqlalchemy import select
        from app.models.export_job import ExportJob, ExportStatus
        from app.models.composition import Composition
        from app.database import AsyncSessionLocal

        async def render():
            async with AsyncSessionLocal() as db:
                # Get export job
                stmt = select(ExportJob).where(ExportJob.id == export_id)
                result = await db.execute(stmt)
                export_job = result.scalar_one_or_none()

                if not export_job:
                    raise ValueError(f"Export job {export_id} not found")

                # Get composition
                comp_stmt = select(Composition).where(Composition.id == export_job.composition_id)
                comp_result = await db.execute(comp_stmt)
                composition = comp_result.scalar_one_or_none()

                if not composition:
                    raise ValueError(f"Composition {export_job.composition_id} not found")

                # Update status
                export_job.status = ExportStatus.PROCESSING
                export_job.progress = 0.0
                await db.commit()

                try:
                    # Simulate export rendering with progress updates
                    # In production, use FFmpeg with progress tracking
                    for progress in [25.0, 50.0, 75.0, 100.0]:
                        export_job.progress = progress
                        await db.commit()

                    # Set output path
                    output_path = (
                        f"projects/{export_job.project_id}/exports/"
                        f"export_{export_id}_{export_job.preset}.{export_job.format}"
                    )
                    export_job.output_path = output_path
                    export_job.file_size = 10485760  # Mock size
                    export_job.status = ExportStatus.COMPLETED
                    export_job.progress = 100.0

                    await db.commit()

                    return {
                        "status": "completed",
                        "export_id": export_id,
                        "output_path": output_path,
                    }

                except Exception as e:
                    logger.error(f"Error rendering export {export_id}: {e}")
                    export_job.status = ExportStatus.FAILED
                    export_job.error_message = str(e)
                    await db.commit()
                    raise

        return asyncio.run(render())

    except Exception as e:
        logger.error(f"Failed to render export {export_id}: {e}")
        raise
