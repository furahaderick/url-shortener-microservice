import asyncio
import logging
import uuid
from datetime import UTC, datetime

from celery.exceptions import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.celery_app import celery_app
from app.core.database import database_url_obj
from app.core.uow import SqlAlchemyUnitOfWork

logger = logging.getLogger(__name__)


def _sanitize_user_agent(user_agent: str | None) -> str:
    if not user_agent:
        return "unknown"
    return user_agent[:100]


async def _persist_click(
    click_id: uuid.UUID,
    short_url_id: uuid.UUID,
    ip_address: str | None,
    user_agent: str,
    referrer: str | None,
    city: str | None,
    country: str | None,
    clicked_at: datetime,
) -> None:
    task_engine = create_async_engine(database_url_obj, echo=False, poolclass=NullPool)
    task_session_factory = async_sessionmaker(
        bind=task_engine, autoflush=False, expire_on_commit=False, class_=AsyncSession
    )

    try:
        async with (
            task_session_factory() as session,
            SqlAlchemyUnitOfWork(session) as uow,
        ):
            short_url = await uow.urls.get_url_by_id(short_url_id)
            if short_url is None:
                logger.warning(
                    "Skipping click_id=%s for missing short_url_id=%s",
                    click_id,
                    short_url_id,
                )
                return

            click_data = {
                "click_id": click_id,
                "short_url_id": short_url_id,
                "ip_address": ip_address[:45] if ip_address else None,
                "user_agent": user_agent,
                "referrer": referrer[:2048] if referrer else None,
                "city": city[:50] if city else None,
                "country": country[:50] if country else None,
                "clicked_at": clicked_at,
            }

            is_new_click = await uow.clicks.add_click_if_new(click_data)

            # Only increment if a new row is inserted
            if is_new_click:
                await uow.urls.increment_click_count(short_url_id)
            else:
                logger.info(
                    "Duplicate click_id=%s ignored for short_url_id=%s",
                    click_id,
                    short_url_id,
                )
            await uow.commit()
    finally:
        await task_engine.dispose()


@celery_app.task(
    bind=True,
    name="analytics.register_click",
    autoretry_for=(OperationalError, TimeoutError),
    retry_backoff=True,
    retry_backoff_max=60,
    retry_jitter=True,
    max_retries=5,
)
def register_click_task(
    _,
    click_id: str,
    short_url_id: str,
    ip_address: str | None = None,
    user_agent: str | None = None,
    referrer: str | None = None,
    city: str | None = None,
    country: str | None = None,
    clicked_at_iso: str | None = None,
) -> None:
    parsed_click_id = uuid.UUID(click_id)
    parsed_id = uuid.UUID(short_url_id)
    sanitized_ua = _sanitize_user_agent(user_agent)
    clicked_at = (
        datetime.fromisoformat(clicked_at_iso) if clicked_at_iso else datetime.now(UTC)
    )

    try:
        asyncio.run(
            _persist_click(
                click_id=parsed_click_id,
                short_url_id=parsed_id,
                ip_address=ip_address,
                user_agent=sanitized_ua,
                referrer=referrer,
                city=city,
                country=country,
                clicked_at=clicked_at,
            )
        )
    except Exception:
        logger.exception(
            "Failed to record click_id=%s for short_url_id=%s",
            click_id,
            short_url_id,
        )
        raise
