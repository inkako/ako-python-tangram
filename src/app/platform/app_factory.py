from collections.abc import Callable
from contextlib import AbstractAsyncContextManager

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError

from app.platform.config.settings import Settings
from app.platform.exception.exceptions import DomainError
from app.platform.exception.handlers import (
    domain_exception_handler,
    http_exception_handler,
    request_validation_exception_handler,
    unhandled_exception_handler,
)
from app.platform.logging import get_logger

logger = get_logger(__name__)


def _register_middlewares(app: FastAPI, settings: Settings):
    """
    Register all middlewares.
    """

    # Register CORS middleware
    if settings.CORS_ENABLED:
        from fastapi.middleware.cors import CORSMiddleware

        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.ALLOWED_ORIGINS,
            allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
            allow_methods=settings.ALLOWED_METHODS,
            allow_headers=settings.ALLOWED_HEADERS,
        )

    # Register GZIP middleware
    if settings.GZIP_ENABLED:
        from fastapi.middleware.gzip import GZipMiddleware

        app.add_middleware(GZipMiddleware, minimum_size=settings.GZIP_MIN_SIZE)

    logger.debug("middlewares registered")


def _register_exception_handlers(app: FastAPI):
    """
    Register all exception handlers.
    """
    app.add_exception_handler(
        RequestValidationError, request_validation_exception_handler,
    )
    app.add_exception_handler(DomainError, domain_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    logger.debug("exception handlers registered")


def create_app(
    router: APIRouter,
    settings: Settings,
    lifespan: Callable[[FastAPI], AbstractAsyncContextManager[None]] | None = None,
) -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        lifespan=lifespan,

    )

    app.include_router(router)

    _register_middlewares(app, settings)
    _register_exception_handlers(app)

    return app
