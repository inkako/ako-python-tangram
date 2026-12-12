from fastapi import APIRouter, Request

from app.platform.auth.authn.account.routers import build_account_routes
from app.platform.auth.authn.core import Principal, Transport
from app.platform.auth.authn.resolution import PrincipalResolver
from app.platform.auth.users.dependencies import UserServiceDep
from app.platform.exception import UnauthenticatedException
from app.platform.logging import get_logger

logger = get_logger(__name__)


class CoAuthn:
    def __init__(
            self,
            transport: Transport,
    ):
        self.transport = transport
        self._resolver = PrincipalResolver(self.transport)

    async def current_user(
            self,
            request: Request,
            user_service: UserServiceDep,
    ) -> Principal:
        """Get the current user."""
        principal = await self._resolver.resolve(request, user_service)
        if principal is None:
            raise UnauthenticatedException("Not authenticated")
        return principal

    @property
    def router(self) -> APIRouter:
        router = APIRouter()

        routes = self.transport.contributes_routes()
        account_routes = build_account_routes(self)

        router.include_router(routes)
        router.include_router(account_routes)

        return router
