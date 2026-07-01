from celery import Celery

from app.core.config import settings

celery_app = Celery("video-gen", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    task_time_limit=1800,        # provider renders can be slow
    task_soft_time_limit=1700,
    broker_connection_retry_on_startup=True,
    task_serializer="json",
    accept_content=["json"],
    result_extended=True,
)
celery_app.autodiscover_tasks(["app.workers"])
