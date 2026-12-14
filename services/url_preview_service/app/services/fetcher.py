import asyncio
from urllib.parse import urlparse

import httpx

from app.core.config import settings
from app.services.circuit_breaker import breaker

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; UrlPreviewBot/1.0)"}


class CircuitOpenError(Exception):
    pass


class FetchError(Exception):
    pass


async def fetch_html(url: str) -> tuple[str, str]:
    """
    Returns (html, final_url).
    Retries on network errors/5xx with exponential backoff.
    """
    domain = urlparse(url).netloc

    if breaker.is_open(domain):
        raise CircuitOpenError(f"Circuit open for {domain}")

    last_error: Exception | None = None

    async with httpx.AsyncClient(
        timeout=settings.fetch_timeout,
        follow_redirects=True,
        headers=HEADERS,
    ) as client:
        for attempt in range(settings.fetch_max_retries):
            try:
                resp = await client.get(url)

                if resp.status_code >= 500:
                    raise httpx.HTTPStatusError(
                        f"Server error {resp.status_code}",
                        request=resp.request,
                        response=resp,
                    )
                if resp.status_code >= 400:
                    # Client errors won't fix themselves
                    # don't retry, don't trip breaker
                    raise FetchError(f"Target returned {resp.status_code}")

                breaker.record_success(domain)
                return resp.text, str(resp.url)

            except FetchError:
                raise
            except httpx.HTTPError as e:
                last_error = e
                if attempt < settings.fetch_max_retries - 1:
                    await asyncio.sleep(settings.fetch_backoff_base * (2**attempt))

    breaker.record_failure(domain)
    raise FetchError(
        f"Failed after {settings.fetch_max_retries} attempts: {last_error}"
    )
