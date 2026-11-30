import logging
import time

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        start_time = time.perf_counter()
        client_host = request.client.host if request.client else "unknown"

        logger.info(
            "Incoming request",
            extra={
                "event": "request_started",
                "method": request.method,
                "path": request.url.path,
                "client_host": client_host,
            },
        )

        try:
            response = await call_next(request)

            processing_time = (time.perf_counter() - start_time) * 1000

            logger.info(
                "Request completed",
                extra={
                    "event": "request_completed",
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "processing_time_ms": round(processing_time, 2),
                    "client_host": client_host,
                },
            )

            return response

        except Exception:
            processing_time = (time.perf_counter() - start_time) * 1000

            logger.exception(
                "Request failed",
                extra={
                    "event": "request_failed",
                    "method": request.method,
                    "path": request.url.path,
                    "processing_time_ms": round(processing_time, 2),
                    "client_host": client_host,
                },
            )

            raise
