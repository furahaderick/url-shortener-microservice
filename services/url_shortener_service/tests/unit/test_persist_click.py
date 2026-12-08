import uuid
from datetime import UTC, datetime

from sqlalchemy import func, select

import app.tasks.click_analytics as analytics
from app.models import Click, ShortUrl


async def test_persist_click_is_idempotent(
    db_session, database_url, test_user, monkeypatch
):
    # 1. Point the task's DB URL to the Testcontainers Postgres instance
    monkeypatch.setattr(analytics, "database_url_obj", database_url)

    # 2. Arrange: Create a ShortUrl in the test database
    short_url = ShortUrl(
        short_code="abc123",
        original_url="https://example.com",
        click_count=0,
        is_active=True,
        owner_id=test_user.id,
    )
    db_session.add(short_url)
    await db_session.commit()
    await db_session.refresh(short_url)

    click_id = uuid.uuid4()
    clicked_at = datetime.now(UTC)

    payload = {
        "click_id": click_id,
        "short_url_id": short_url.id,
        "ip_address": "197.243.10.5",
        "user_agent": "Mozilla/5.0",
        "referrer": "https://google.com",
        "city": "Kigali",
        "country": "Rwanda",
        "clicked_at": clicked_at,
    }

    # 3. Act: Run persistence 2x with the exact same click_id
    await analytics._persist_click(**payload)
    await analytics._persist_click(**payload)

    # 4. Assert: Only 1 Click row exists and click_count is 1 (not 2)
    await db_session.refresh(short_url)
    assert short_url.click_count == 1

    count_stmt = (
        select(func.count()).select_from(Click).where(Click.click_id == click_id)
    )
    row_count = (await db_session.execute(count_stmt)).scalar_one()
    assert row_count == 1
