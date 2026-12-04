from app.platform.auth.authn.storage.base import StorageBackend

_backend: StorageBackend | None = None

def get_storage() -> StorageBackend:
    """Return the bound backend initialized at startup."""
    return _backend

def set_backend(backend: StorageBackend) -> None:
    """Bind the process-wide cache backend.

    Called from :func:`initialize_storage` at startup. """
    global _backend
    _backend = backend

def reset_storage() -> None:
    """Unbind the current backend.

    For tests and shutdown."""
    global _backend
    _backend = None