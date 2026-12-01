from typing import Annotated

from fastapi import APIRouter, Depends

from app.platform.auth.authn.core import Principal
from app.platform.auth.authn.protocols import SupportsCurrentUser
from app.platform.logging import get_logger

logger = get_logger(__name__)


def build_account_routes(authn: SupportsCurrentUser) -> APIRouter:
    router = APIRouter(tags=["account"])

    @router.get("/me")
    async def me(principal: Annotated[Principal, Depends(authn.current_user)]) -> dict:
        """Return the authenticated principal's profile."""
        return {
            "id": principal.user_id,
            "username": principal.user.username if principal.user else None,
            "is_superuser": principal.is_superuser,
        }

    return router
