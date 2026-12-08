from celery import Celery
from celery.schedules import crontab

from app.core.config import settings


def get_celery_broker_url():
    host = settings.REDIS_HOST
    port = settings.REDIS_PORT
    db = settings.CELERY_BROKER_DB
    return f"redis://{host}:{port}/{db}"


def get_celery_result_backend_url():
    host = settings.REDIS_HOST
    port = settings.REDIS_PORT
    db = settings.CELERY_RESULT_BACKEND_DB
    return f"redis://{host}:{port}/{db}"


celery_app = Celery(
    "url_shortener",
    broker=get_celery_broker_url(),
    backend=get_celery_result_backend_url(),
    include=["app.tasks.click_analytics", "app.tasks.url_archiving"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "archive-expired-urls-nightly": {
            "task": "archiving.archive_expired_urls",
            "schedule": crontab(hour=1, minute=0),  # daily at 01:00 UTC
        },
    },
)
