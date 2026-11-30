from app.platform.auth.authn.co_authn import CoAuthn
from app.platform.auth.authn.constants import CSRF_STORAGE_PREFIX, SESSION_STORAGE_PREFIX
from app.platform.auth.authn.core import SameSite
from app.platform.auth.authn.transports.session.transport import SessionTransport
from app.platform.auth.users.service import get_user_service
from app.platform.config.settings import get_settings
from app.platform.storage.stores.redis import get_redis_store

settings = get_settings()
user_service = get_user_service()
redis_store = get_redis_store()


def _session_transport() -> SessionTransport:
    return SessionTransport(
        user_service=user_service,
        store=redis_store,
        csrf_enabled=settings.CSRF_PROTECTION_ENABLED,
        session_key_prefix=settings.SESSION_STORAGE_PREFIX if settings.SESSION_STORAGE_PREFIX else SESSION_STORAGE_PREFIX,
        csrf_key_prefix=settings.CSRF_STORAGE_PREFIX if settings.CSRF_STORAGE_PREFIX else CSRF_STORAGE_PREFIX,
        secret_key=settings.SECRET_KEY,
        session_timeout_minutes=settings.SESSION_TIMEOUT_MINUTES,
        remember_me_days=settings.REMEMBER_ME_DAYS,
        max_sessions_per_user=settings.MAX_SESSIONS_PER_USER,
        cookie_path=settings.COOKIE_PATH,
        cookie_secure=settings.COOKIE_SECURE,
        cookie_samesite=SameSite(settings.COOKIE_SAMESITE),
    )


session_transport = _session_transport()

co_authn = CoAuthn(
    session_transport,
    store=redis_store,
)
