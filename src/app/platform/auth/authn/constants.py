from app.platform.constant.constants import SECONDS_PER_HOUR

# ===========================================
# Storage / storage
# ===========================================
# Suffix appended to the prefix root for the per-user session index (redis).
USER_INDEX_INFIX = "users:"

CSRF_TOKEN_BYTES = 32

USER_INDEX_TTL_BUFFER_SECONDS = SECONDS_PER_HOUR

# Session-metadata keys.
REMEMBER_ME_META_KEY = "remember_me"
CSRF_TOKEN_ID_META_KEY = "csrf_token_id"

# ===========================================
# cookie/header names
# ===========================================
SESSION_COOKIE_NAME = "session_id"
CSRF_COOKIE_NAME = "csrf_token"
CSRF_HEADER_NAME = "X-CSRF-Token"

# HTTP methods that don't mutate state and are therefore exempt from CSRF.
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS", "TRACE"})
