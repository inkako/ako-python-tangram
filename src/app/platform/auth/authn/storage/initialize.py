from app.platform.auth.authn.storage.backend import get_storage, reset_storage, set_backend
from app.platform.config.enums import StorageType
from app.platform.config.settings import get_settings
from app.platform.logging import get_logger

logger = get_logger(__name__)


async def initialize_storage() -> None:
    """Build and bind the single cache backend chosen by settings.

    Runs during application startup.
    """
    settings = get_settings()

    if settings.SESSION_STORAGE == StorageType.REDIS:
        from app.platform.auth.authn.storage.backends.redis import RedisStore

        set_backend(RedisStore(
            host=settings.STORE_REDIS_HOST,
            port=settings.STORE_REDIS_PORT,
            db=settings.STORE_REDIS_DB,
            username=settings.STORE_REDIS_USERNAME,
            password=settings.STORE_REDIS_PASSWORD,
            socket_timeout=settings.STORE_REDIS_CONNECT_TIMEOUT,
            max_connections=settings.STORE_REDIS_POOL_SIZE,
        ))
    else:
        logger.warning("Only redis is supported as storage currently")


async def close_storage() -> None:
    """Close the storage connection."""
    settings = get_settings()
    if settings.SESSION_STORAGE == StorageType.REDIS:
        await get_storage().close()
        reset_storage()
