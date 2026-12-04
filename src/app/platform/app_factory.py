from collections.abc import Callable
from contextlib import AbstractAsyncContextManager, AsyncExitStack, asynccontextmanager

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError

from app.platform.auth.authn.storage.initialize import close_storage, initialize_storage
from app.platform.config.settings import Settings
from app.platform.database.initialize import close_database
from app.platform.exception.exceptions import DomainError
from app.platform.exception.handlers import (
    domain_exception_handler,
    http_exception_handler,
    request_validation_exception_handler,
    unhandled_exception_handler,
)
from app.platform.logging import get_logger

logger = get_logger(__name__)


def lifespan_factory(
        settings: Settings,
) -> Callable[[FastAPI], AbstractAsyncContextManager[None]]:

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        """AsyncExitStack 是 contextlib 提供的异步上下文管理器栈：
        运行时按需把任意数量的清理动作（push_async_callback / enter_async_context）压栈，
        离开 async with 时自动逆序 await 执行，把不确定的条件分支变成一层嵌套，同时保证异常/取消下清理不漏

        push_async_callback 只把回调压进栈底的 _exit_callbacks 队列，绝不执行它，立刻返回（返回的就是回调本身，所以也能当装饰器用）。
        真正的执行时机只有一个：async with AsyncExitStack() 块退出时，__aexit__ 按 LIFO 逆序 await 每个回调。

        启动阶段抛异常时：__aexit__(exc_type, exc, tb) 被调用，回调照常逆序执行；若某回调自己也抛异常，
        Python 3.11+ 会通过 ExceptionGroup 收集所有失败并链式关联原始异常，不会互相吞没。
        """
        async with AsyncExitStack() as teardown:
            logger.debug("lifespan started")

            # database
            teardown.push_async_callback(close_database)

            # session storage
            if settings.STORE_ENABLED:
                await initialize_storage()
                teardown.push_async_callback(close_storage)

            logger.debug("lifespan finished")
        yield

    return lifespan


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


def _register_exception_handlers(app: FastAPI, settings: Settings):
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
    if lifespan is None:
        lifespan = lifespan_factory(settings)

    app = FastAPI(
        title=settings.APP_NAME,
        lifespan=lifespan,

    )

    app.include_router(router)

    _register_middlewares(app, settings)
    _register_exception_handlers(app, settings)

    return app
