import os

from celery import Celery

from app import config  # noqa: F401  (loads .env before reading broker settings)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
EAGER = os.getenv("CELERY_ALWAYS_EAGER", "0") == "1"  # In tests, run tasks immediately without Redis

celery_app = Celery("supply_chain", include=["app.tasks"])

if EAGER:
    celery_app.conf.update(
        broker_url="memory://",
        result_backend="cache+memory://",
        task_always_eager=True,
        task_store_eager_result=True,
    )
else:
    celery_app.conf.update(broker_url=REDIS_URL, result_backend=REDIS_URL)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    result_expires=3600,
    broker_connection_retry_on_startup=True,
)


_minutes = int(os.getenv("INGEST_EVERY_MINUTES", "0"))
if _minutes > 0:
    celery_app.conf.beat_schedule = {
        "ingest-events-periodic": {
            "task": "app.tasks.ingest_events_file",
            "schedule": _minutes * 60.0,
            "args": ["events.csv"],
        }
    }