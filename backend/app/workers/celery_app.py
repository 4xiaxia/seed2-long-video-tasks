"""Celery application configuration."""

from celery import Celery

from app.config import settings

# Create Celery app
celery_app = Celery(
    "longvideo",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.video_tasks",
        "app.workers.seedance_tasks",
        "app.workers.composition_tasks",
        "app.workers.export_tasks",
    ],
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour
    task_soft_time_limit=3300,  # 55 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_always_eager=settings.celery_task_always_eager,
    task_routes={
        "app.workers.video_tasks.*": {"queue": "video"},
        "app.workers.seedance_tasks.*": {"queue": "generation"},
        "app.workers.composition_tasks.*": {"queue": "composition"},
        "app.workers.export_tasks.*": {"queue": "export"},
    },
)

# Optional: Configure periodic tasks with Celery Beat
celery_app.conf.beat_schedule = {
    "cleanup-old-files": {
        "task": "app.workers.video_tasks.cleanup_old_temp_files",
        "schedule": 3600.0,  # Every hour
    },
}
