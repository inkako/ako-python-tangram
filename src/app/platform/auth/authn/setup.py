from typing import Literal, cast

from app.platform.auth.authn.co_authn import CoAuthn
from app.platform.auth.authn.storage.backend import get_storage
from app.platform.auth.authn.transports.session.transport import SessionTransport
from app.platform.config.settings import get_settings

settings = get_settings()
store = get_storage()

def _session_transport() -> SessionTransport:
    return SessionTransport(
        store=store,
        csrf_enabled=settings.CSRF_PROTECTION_ENABLED,
        session_key_prefix=settings.SESSION_STORAGE_PREFIX,
        csrf_key_prefix=settings.CSRF_STORAGE_PREFIX,
        secret_key=settings.SECRET_KEY,
        session_timeout_minutes=settings.SESSION_TIMEOUT_MINUTES,
        remember_me_days=settings.REMEMBER_ME_DAYS,
        max_sessions_per_user=settings.MAX_SESSIONS_PER_USER,
        cookie_path=settings.COOKIE_PATH,
        cookie_secure=settings.COOKIE_SECURE,
        cookie_samesite=cast(Literal["lax", "strict", "none"], settings.COOKIE_SAMESITE),
    )


_transport = _session_transport()

authn = CoAuthn(_transport)
