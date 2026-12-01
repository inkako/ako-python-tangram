from typing import Any, Protocol

from app.platform.auth.authn.core import Principal


class SupportsCurrentUser(Protocol):
    """Duck-typed authn facade: anything exposing a ``current_user`` dependency callable."""

    async def current_user(
            self,
            request: Any,
            db_session: Any,
    ) -> Principal: ...
