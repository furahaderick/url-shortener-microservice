import asyncio
import logging
from datetime import UTC, datetime

from celery.exceptions import OperationalError
from redis.exceptions import RedisError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.celery_app import celery_app
from app.core.database import database_url_obj
from app.core.redis_client import create_redis_client
from app.core.uow import SqlAlchemyUnitOfWork
from app.services.cache_service import CacheService

logger = logging.getLogger(__name__)


async def _invalidate_url_cache(short_codes: list[str]) -> None:
    if not short_codes:
        return

    redis_cache = create_redis_client()
    cache_service = CacheService(redis=redis_cache)

    try:
        for short_code in short_codes:
            try:
                await cache_service.delete(f"url:{short_code}")
            except RedisError:
                logger.warning("Failed to delete cache key url:%s", short_code)
    finally:
        await redis_cache.aclose()


async def _archive_expired_urls() -> int:
    now = datetime.now(UTC)
    task_engine = create_async_engine(database_url_obj, echo=False, poolclass=NullPool)
    task_session_factory = async_sessionmaker(
        bind=task_engine, autoflush=False, expire_on_commit=False, class_=AsyncSession
    )

    archived_codes: list[str] = []

    try:
        async with (
            task_session_factory() as session,
            SqlAlchemyUnitOfWork(session) as uow,
        ):
            archived_codes = await uow.urls.archive_expired_urls(as_of=now)
            await uow.commit()

    finally:
        await task_engine.dispose()

    await _invalidate_url_cache(archived_codes)
    return len(archived_codes)


@celery_app.task(
    bind=True,
    name="archiving.archive_expired_urls",
    autoretry_for=(OperationalError, TimeoutError),
    retry_backoff=True,
    retry_backoff_max=60,
    retry_jitter=True,
    max_retries=5,
)
def archive_expired_urls_task(_) -> int:
    try:
        archived_count = asyncio.run(_archive_expired_urls())
        logger.info("Archived %d expired short URLs", archived_count)
        return archived_count
    except Exception:
        logger.exception("Failed to archive expired short URLs")
        raise
