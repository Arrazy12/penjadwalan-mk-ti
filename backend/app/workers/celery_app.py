from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "jadwal_mk",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Jakarta",
    enable_utc=True,
    worker_max_tasks_per_child=100,
    worker_max_memory_per_child=1024 * 1024,  # 1 GB
)
