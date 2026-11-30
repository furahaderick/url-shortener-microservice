import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    AliasAlreadyExistsException,
    InsufficientPermissionsException,
    InvalidCredentialsException,
    InvalidRedirectException,
    InvalidTokenException,
    InvalidUrlException,
    UrlExpiredException,
    UrlInactiveException,
    UrlNotFoundException,
    UserAlreadyExistsException,
    UserNotFoundException,
)

logger = logging.getLogger(__name__)


async def internal_server_error_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.exception(
        "Unhandled application exception",
        extra={
            "event": "unhandled_exception",
            "method": request.method,
            "path": request.url.path,
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "exception_type": type(exc).__name__,
        },
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred.",
        },
    )


async def invalid_url_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"success": False, "code": "BAD_REQUEST", "message": str(exc)},
    )


async def user_already_exists_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"success": False, "code": "CONFLICT", "message": str(exc)},
    )


async def user_not_found_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"success": False, "code": "NOT_FOUND", "message": str(exc)},
    )


async def url_not_found_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"success": False, "code": "NOT_FOUND", "message": str(exc)},
    )


async def url_inactive_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"success": False, "code": "FORBIDDEN", "message": str(exc)},
    )


async def url_expired_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_410_GONE,
        content={"success": False, "code": "GONE", "message": str(exc)},
    )


async def invalid_credentials_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.warning(
        "Authentication failed",
        extra={
            "event": "authentication_failed",
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else "unknown",
            "status_code": status.HTTP_401_UNAUTHORIZED,
        },
    )

    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"success": False, "code": "UNAUTHORIZED", "message": str(exc)},
        headers={"WWW-Authenticate": "Bearer"},
    )


async def invalid_token_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.warning(
        "Invalid authentication token",
        extra={
            "event": "invalid_token",
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else "unknown",
            "status_code": status.HTTP_401_UNAUTHORIZED,
        },
    )

    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"success": False, "code": "UNAUTHORIZED", "message": str(exc)},
        headers={"WWW-Authenticate": "Bearer"},
    )


async def insufficient_permissions_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.warning(
        "Insufficient permissions",
        extra={
            "event": "insufficient_permissions",
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else "unknown",
            "status_code": status.HTTP_403_FORBIDDEN,
        },
    )

    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"success": False, "code": "FORBIDDEN", "message": str(exc)},
    )


async def invalid_redirect_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.warning(
        "Invalid redirect attempt",
        extra={
            "event": "invalid_redirect",
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else "unknown",
            "status_code": status.HTTP_403_FORBIDDEN,
        },
    )

    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"success": False, "code": "FORBIDDEN", "message": str(exc)},
    )


async def alias_already_exists_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"success": False, "code": "CONFLICT", "message": str(exc)},
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(InvalidUrlException, invalid_url_handler)
    app.add_exception_handler(UserAlreadyExistsException, user_already_exists_handler)
    app.add_exception_handler(UserNotFoundException, user_not_found_handler)
    app.add_exception_handler(UrlNotFoundException, url_not_found_handler)
    app.add_exception_handler(UrlInactiveException, url_inactive_handler)
    app.add_exception_handler(UrlExpiredException, url_expired_handler)
    app.add_exception_handler(InvalidCredentialsException, invalid_credentials_handler)
    app.add_exception_handler(InvalidTokenException, invalid_token_handler)
    app.add_exception_handler(
        InsufficientPermissionsException, insufficient_permissions_handler
    )
    app.add_exception_handler(InvalidRedirectException, invalid_redirect_handler)
    app.add_exception_handler(AliasAlreadyExistsException, alias_already_exists_handler)
    app.add_exception_handler(Exception, internal_server_error_handler)
