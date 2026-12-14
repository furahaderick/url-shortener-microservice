
import asyncio
import logging
from collections.abc import Coroutine
from typing import Any, cast

from fastapi import Depends, HTTPException, Request, Response, status
from pyrate_limiter import Duration, Limiter, Rate, RedisBucket
from redis.exceptions import RedisError

logger = logging.getLogger(__name__)


def rate_limit(times: int, seconds: int):
    limiter_instance: Limiter | None = None
    initialization_lock = asyncio.Lock()

    bucket_key = f"app:rate-limit:{times}:{seconds}"

    async def dependency(req: Request, res: Response):
        nonlocal limiter_instance

        try:
            if limiter_instance is None:
                async with initialization_lock:
                    if limiter_instance is None:
                        rates = [Rate(times, Duration.SECOND * seconds)]

                        bucket = await cast(
                            Coroutine[Any, Any, RedisBucket],
                            RedisBucket.init(
                                rates,
                                req.app.state.redis,
                                bucket_key,
                            ),
                        )

                        limiter_instance = Limiter(bucket)

            # Identify the client making the request.
            client_ip = (
                req.client.host if req.client else "unknown"
            )

            # Do not block the request while waiting for a permit.
            allowed = await limiter_instance.try_acquire_async(
                client_ip,
                blocking=False,
            )

            if not allowed:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please try again later.",
                    headers={"Retry-After": str(seconds)},
                )

        except RedisError as exc:
            logger.warning(
                "Redis unavailable; bypassing rate limiter",
                extra={"error_type": type(exc).__name__},
            )

    return Depends(dependency)
