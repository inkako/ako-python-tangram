from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.apis import app_router
from app.platform import create_app
from app.platform.config.settings import get_settings
from app.platform.database.session import (
    POOL_SIZE,
    dispose_db_pool,
    local_async_engine,
    warmup_db_pool,
)
from app.platform.logging import get_logger
from app.platform.auth.authn.storage.stores import (
    WARMUP_SIZE,
    dispose_redis_store,
    redis_store,
    warmup_redis_store,
)

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # 启动：连接池预热（DB + Redis）。失败则 fail-fast，避免带病服务。
    try:
        logger.info("warming up DB pool, target_size=%s", POOL_SIZE)
        await warmup_db_pool()
        logger.info("DB pool ready | %s", local_async_engine.pool.status())

        if settings.STORE_ENABLED:
            logger.info("warming up Redis pool, target_size=%s", WARMUP_SIZE)
            await warmup_redis_store()
            logger.info(
                "Redis pool ready | max_connections=%s socket_timeout=%s",
                redis_store.client.connection_pool.max_connections,
                redis_store.client.connection_pool.connection_kwargs.get("socket_timeout"),
            )
    except Exception:
        logger.exception("pool warmup failed; aborting startup")
        raise

    try:
        yield
    finally:
        # 关闭：逆序释放，先 Redis 再 DB
        if settings.STORE_ENABLED:
            await dispose_redis_store()
            logger.info("Redis pool disposed")
        await dispose_db_pool()
        logger.info("DB pool disposed")


app = create_app(
    app_router,
    settings,
    lifespan=lifespan,
)
