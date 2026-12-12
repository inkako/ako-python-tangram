from starlette.requests import Request

from app.platform.auth.authn.core import AuthContext, Principal, Transport
from app.platform.auth.users.service import UserService


class PrincipalResolver:
    def __init__(
            self,
            transport: Transport,
    ):
        self.transport = transport

    async def resolve(
            self,
            request: Request,
            user_service: UserService,
            *,
            enforce_csrf: bool = True,
    ) -> Principal | None:
        """Resolve the principal for the given request and transport."""
        # cache todo

        # construct an authentication context
        ctx = self._auth_ctx(request, user_service, enforce_csrf)

        # get principal by authenticate with transport
        return await self.transport.authenticate(ctx)

    @classmethod
    def _auth_ctx(
            cls,
            request: Request,
            user_service: UserService,
            enforce_csrf: bool,
    ) -> AuthContext:
        return AuthContext(
            request=request,
            user_service=user_service,
            enforce_csrf=enforce_csrf,
        )
