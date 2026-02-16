"""Video processing Celery tasks."""

import logging
from celery import Task

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


class DatabaseTask(Task):
    """Base task with database session."""

    _db = None

    @property
    def db(self):
        """Get database session."""
        if self._db is None:
            from app.database import AsyncSessionLocal
            self._db = AsyncSessionLocal()
        return self._db


@celery_app.task(bind=True, base=DatabaseTask, name="app.workers.video_tasks.process_video")
def process_video_task(self, video_id: int) -> dict[str, str]:
    """
    Process uploaded video: extract metadata, transcribe, detect scenes.

    Args:
        video_id: Video ID

    Returns:
        Processing result
    """
    logger.info(f"Processing video {video_id}")

    try:
        # Import here to avoid circular imports
        import asyncio
        from sqlalchemy import select
        from app.models.video import Video, ProcessingStatus
        from app.database import AsyncSessionLocal

        async def process():
            async with AsyncSessionLocal() as db:
                # Get video
                stmt = select(Video).where(Video.id == video_id)
                result = await db.execute(stmt)
                video = result.scalar_one_or_none()

                if not video:
                    raise ValueError(f"Video {video_id} not found")

                # Update status
                video.processing_status = ProcessingStatus.PROCESSING
                await db.commit()

                try:
                    # Simulate video processing
                    # In production, call actual video processing services
                    video.duration = 120.0
                    video.width = 1920
                    video.height = 1080
                    video.fps = 30.0
                    video.processing_status = ProcessingStatus.COMPLETED

                    await db.commit()

                    # Queue transcription and scene detection
                    transcribe_video_task.delay(video_id)
                    detect_scenes_task.delay(video_id)

                    return {"status": "completed", "video_id": video_id}

                except Exception as e:
                    logger.error(f"Error processing video {video_id}: {e}")
                    video.processing_status = ProcessingStatus.FAILED
                    video.error_message = str(e)
                    await db.commit()
                    raise

        return asyncio.run(process())

    except Exception as e:
        logger.error(f"Failed to process video {video_id}: {e}")
        raise


@celery_app.task(bind=True, name="app.workers.video_tasks.transcribe_video")
def transcribe_video_task(self, video_id: int) -> dict[str, str]:
    """
    Transcribe video audio using Whisper.

    Args:
        video_id: Video ID

    Returns:
        Transcription result
    """
    logger.info(f"Transcribing video {video_id}")

    try:
        import asyncio
        from sqlalchemy import select
        from app.models.video import Video
        from app.models.transcript import Transcript
        from app.database import AsyncSessionLocal

        async def transcribe():
            async with AsyncSessionLocal() as db:
                # Get video
                stmt = select(Video).where(Video.id == video_id)
                result = await db.execute(stmt)
                video = result.scalar_one_or_none()

                if not video:
                    raise ValueError(f"Video {video_id} not found")

                # Simulate transcription (replace with actual Whisper call)
                transcript = Transcript(
                    video_id=video_id,
                    full_text="This is a sample transcript of the video content...",
                    language="en",
                    confidence=0.95,
                    segments={
                        "segments": [
                            {"id": 1, "start": 0.0, "end": 5.0, "text": "This is a sample"},
                            {"id": 2, "start": 5.0, "end": 10.0, "text": "transcript of the video"},
                        ]
                    },
                )

                db.add(transcript)
                await db.commit()

                return {"status": "completed", "video_id": video_id}

        return asyncio.run(transcribe())

    except Exception as e:
        logger.error(f"Failed to transcribe video {video_id}: {e}")
        raise


@celery_app.task(bind=True, name="app.workers.video_tasks.detect_scenes")
def detect_scenes_task(self, video_id: int) -> dict[str, str]:
    """
    Detect scenes in video.

    Args:
        video_id: Video ID

    Returns:
        Scene detection result
    """
    logger.info(f"Detecting scenes in video {video_id}")

    try:
        import asyncio
        from sqlalchemy import select
        from app.models.video import Video
        from app.models.scene import Scene
        from app.database import AsyncSessionLocal

        async def detect():
            async with AsyncSessionLocal() as db:
                # Get video
                stmt = select(Video).where(Video.id == video_id)
                result = await db.execute(stmt)
                video = result.scalar_one_or_none()

                if not video:
                    raise ValueError(f"Video {video_id} not found")

                # Simulate scene detection (replace with actual PySceneDetect)
                scenes_data = [
                    {"scene_number": 1, "start_time": 0.0, "end_time": 30.0},
                    {"scene_number": 2, "start_time": 30.0, "end_time": 60.0},
                    {"scene_number": 3, "start_time": 60.0, "end_time": 120.0},
                ]

                for scene_data in scenes_data:
                    scene = Scene(
                        video_id=video_id,
                        scene_number=scene_data["scene_number"],
                        start_time=scene_data["start_time"],
                        end_time=scene_data["end_time"],
                    )
                    db.add(scene)

                await db.commit()

                return {"status": "completed", "video_id": video_id, "scenes": len(scenes_data)}

        return asyncio.run(detect())

    except Exception as e:
        logger.error(f"Failed to detect scenes in video {video_id}: {e}")
        raise


@celery_app.task(name="app.workers.video_tasks.cleanup_old_temp_files")
def cleanup_old_temp_files() -> dict[str, int]:
    """
    Cleanup old temporary files.

    Returns:
        Cleanup statistics
    """
    logger.info("Cleaning up old temporary files")
    # Implementation for cleanup
    return {"deleted": 0}
