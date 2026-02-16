"""Seedance generation Celery tasks."""

import logging
from celery import Task

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="app.workers.seedance_tasks.generate_broll")
def generate_broll_task(self, generation_id: int) -> dict[str, str]:
    """
    Generate B-roll video task.

    Args:
        generation_id: Generation ID

    Returns:
        Generation result
    """
    logger.info(f"Generating B-roll for generation {generation_id}")

    try:
        import asyncio
        from sqlalchemy import select
        from app.models.generation import Generation, GenerationStatus
        from app.database import AsyncSessionLocal
        from app.services.seedance_service import SeedanceService

        async def generate():
            async with AsyncSessionLocal() as db:
                # Get generation
                stmt = select(Generation).where(Generation.id == generation_id)
                result = await db.execute(stmt)
                generation = result.scalar_one_or_none()

                if not generation:
                    raise ValueError(f"Generation {generation_id} not found")

                # Update status
                generation.status = GenerationStatus.PROCESSING
                await db.commit()

                try:
                    # Call Seedance service
                    seedance_service = SeedanceService()
                    result = await seedance_service.get_job_status(generation.external_job_id)

                    # Update with result
                    generation.status = GenerationStatus.COMPLETED
                    generation.result_url = result.get("result_url")
                    generation.metadata = result.get("metadata")

                    await db.commit()

                    return {"status": "completed", "generation_id": generation_id}

                except Exception as e:
                    logger.error(f"Error generating B-roll {generation_id}: {e}")
                    generation.status = GenerationStatus.FAILED
                    generation.error_message = str(e)
                    await db.commit()
                    raise

        return asyncio.run(generate())

    except Exception as e:
        logger.error(f"Failed to generate B-roll {generation_id}: {e}")
        raise


@celery_app.task(bind=True, name="app.workers.seedance_tasks.generate_multishot")
def generate_multishot_task(self, generation_id: int) -> dict[str, str]:
    """
    Generate multi-shot video task.

    Args:
        generation_id: Generation ID

    Returns:
        Generation result
    """
    logger.info(f"Generating multi-shot for generation {generation_id}")

    try:
        import asyncio
        from sqlalchemy import select
        from app.models.generation import Generation, GenerationStatus
        from app.database import AsyncSessionLocal
        from app.services.seedance_service import SeedanceService

        async def generate():
            async with AsyncSessionLocal() as db:
                # Get generation
                stmt = select(Generation).where(Generation.id == generation_id)
                result = await db.execute(stmt)
                generation = result.scalar_one_or_none()

                if not generation:
                    raise ValueError(f"Generation {generation_id} not found")

                # Update status
                generation.status = GenerationStatus.PROCESSING
                await db.commit()

                try:
                    # Call Seedance service
                    seedance_service = SeedanceService()
                    result = await seedance_service.get_job_status(generation.external_job_id)

                    # Update with result
                    generation.status = GenerationStatus.COMPLETED
                    generation.result_url = result.get("result_url")
                    generation.metadata = result.get("metadata")

                    await db.commit()

                    return {"status": "completed", "generation_id": generation_id}

                except Exception as e:
                    logger.error(f"Error generating multi-shot {generation_id}: {e}")
                    generation.status = GenerationStatus.FAILED
                    generation.error_message = str(e)
                    await db.commit()
                    raise

        return asyncio.run(generate())

    except Exception as e:
        logger.error(f"Failed to generate multi-shot {generation_id}: {e}")
        raise
