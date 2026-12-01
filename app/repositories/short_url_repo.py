from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.short_url import ShortUrl
from app.repositories.interfaces import ShortUrlRepository


class SqlAlchemyShortUrlRepo(ShortUrlRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def active_urls(self) -> list[ShortUrl]:
        now = datetime.now(UTC)

        stmt = (
            select(ShortUrl)
            .options(joinedload(ShortUrl.owner))
            .where(
                ShortUrl.is_active.is_(True),
                (ShortUrl.expires_at.is_(None)) | (ShortUrl.expires_at > now),
            )
        )

        result = await self.session.scalars(stmt)
        return list(result.all())

    async def expired_urls(self) -> list[ShortUrl]:
        now = datetime.now(UTC)

        stmt = (
            select(ShortUrl)
            .options(joinedload(ShortUrl.owner))
            .where(
                ShortUrl.expires_at.is_not(None),
                ShortUrl.expires_at <= now,
            )
        )

        result = await self.session.scalars(stmt)
        return list(result.all())

    async def popular_urls(self) -> list[ShortUrl]:
        stmt = (
            select(ShortUrl)
            .options(joinedload(ShortUrl.owner))
            .order_by(ShortUrl.click_count.desc())
        )

        result = await self.session.scalars(stmt)
        return list(result.all())

    async def add_url(self, url: ShortUrl) -> ShortUrl:
        self.session.add(url)
        await self.session.flush()
        return url

    async def get_user_urls(self, user_id: UUID) -> Sequence[ShortUrl]:
        stmt = select(ShortUrl).where(
            ShortUrl.owner_id == user_id, ShortUrl.is_active.is_(True)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_url_by_short_code_and_user_id(
        self, short_code: str, user_id: UUID
    ) -> ShortUrl | None:
        stmt = select(ShortUrl).where(
            ShortUrl.short_code == short_code,
            ShortUrl.owner_id == user_id,
            ShortUrl.is_active.is_(True),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_url_by_short_code(self, short_code: str) -> ShortUrl | None:
        stmt = select(ShortUrl).where(ShortUrl.short_code == short_code)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def update_url(self, url: ShortUrl, url_data: dict) -> ShortUrl:
        for key, value in url_data.items():
            setattr(url, key, value)

        await self.session.flush()
        return url

    async def find_by_original_url_and_user_id(
        self, original_url: str, user_id: UUID
    ) -> ShortUrl | None:
        stmt = select(ShortUrl).where(
            ShortUrl.original_url == original_url, ShortUrl.owner_id == user_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def count_active_urls_by_user_id(self, user_id: UUID) -> int:
        stmt = select(func.count(ShortUrl.id)).where(
            ShortUrl.owner_id == user_id,
            ShortUrl.is_active.is_(True),
            ShortUrl.expires_at.is_(None) | (ShortUrl.expires_at > func.now()),
        )

        result = await self.session.scalar(stmt)

        return result or 0

    async def get_url_by_alias(self, custom_alias: str) -> ShortUrl | None:
        stmt = select(ShortUrl).where(
            ShortUrl.custom_alias == custom_alias,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_url_by_id(self, url_id: UUID) -> ShortUrl | None:
        stmt = select(ShortUrl).where(ShortUrl.id == url_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def increment_click_count(self, url_id: UUID, amount: int = 1) -> None:
        stmt = (
            update(ShortUrl)
            .where(ShortUrl.id == url_id)
            .values(click_count=ShortUrl.click_count + amount)
        )
        await self.session.execute(stmt)

    async def archive_expired_urls(self, as_of: datetime | None = None) -> list[str]:
        cutoff = as_of or datetime.now(UTC)

        stmt = (
            update(ShortUrl)
            .where(
                ShortUrl.is_active.is_(True),
                ShortUrl.expires_at.is_not(None),
                ShortUrl.expires_at <= cutoff,
            )
            .values(is_active=False)
            .returning(ShortUrl.short_code)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
