
import logging

import httpx

logger = logging.getLogger(__name__)


class PreviewClient:
    def __init__(
        self,
        base_url: str,
        timeout: float = 20.0,
        client: httpx.AsyncClient | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.client = client or httpx.AsyncClient(timeout=timeout)

    async def fetch(self, url: str) -> dict[str, str | None]:
        """Returns title/description/favicon, or {} on any failure."""
        try:
            resp = await self.client.get(
                f"{self.base_url}/api/v1/preview",
                params={"url": url},
            )
        except httpx.HTTPError as exc:
            logger.warning("Preview service unreachable for %s: %s", url, exc)
            return {}

        if resp.status_code != 200:
            logger.info(
                "Preview failed for %s: %s %s",
                url,
                resp.status_code,
                resp.text,
            )
            return {}

        data = resp.json()

        return {
            "title": data.get("title") or None,
            "description": data.get("description") or None,
            "favicon": data.get("favicon") or None,
        }

    async def close(self) -> None:
        await self.client.aclose()
