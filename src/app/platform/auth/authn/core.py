from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Literal

from fastapi import APIRouter
from fastapi.security import OAuth2PasswordRequestForm
from starlette.requests import Request
from starlette.responses import Response

from app.platform.auth.users.models import User
from app.platform.constant.enums import AccountStatusEnum
from app.platform.exception import UnauthenticatedException
from app.platform.logging import get_logger
from app.platform.util import canonical_identifier, verify_password
from app.platform.auth.users.service import UserService

logger = get_logger(__name__)


@dataclass(frozen=True)
class Principal:
    user_id: Any
    user: User | None = None
    is_superuser: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthContext:
    request: Request
    user_service: UserService
    enforce_csrf: bool
    _cache: dict[Any, Any] = field(default_factory=dict)

    async def resolve_user(
            self,
            user_id: Any,
    ) -> User | None:
        """Shared identity resolver - load the user row for ``user_id`` (cached per request)."""
        if user_id in self._cache:
            return self._cache[user_id]

        user = await self.user_service.get_by_id(user_id)
        self._cache[user_id] = user
        return user

    @staticmethod
    def build_principal(
            *,
            user_id: Any,
            user: User | None,
            metadata: dict[str, Any] | None = None,
    ) -> Principal:
        """Construct a Principal, filling status flags from the user row."""
        return Principal(
            user_id=user_id,
            user=user,
            is_superuser=user.is_superuser if user is not None else False,
            metadata=metadata or {},
        )


class Transport(ABC):
    def contributes_routes(self) -> APIRouter | None:
        return None

    async def _authenticate_password(
            self,
            identifier: str,
            password: str,
            user_service: UserService,
            *,
            request: Request,
    ) -> User:
        login_id = canonical_identifier(identifier)

        user = await user_service.get(username=login_id)
        if user is None:
            logger.warning("Invalid username: %s", login_id)
            raise UnauthenticatedException("Invalid username or password")

        if AccountStatusEnum.ACTIVE != user.account_status:
            logger.warning("User is not active, username: %s, account_status: %s", login_id, user.account_status)
            raise UnauthenticatedException("User is not active")

        is_passed = verify_password(password, user.password)
        if not is_passed:
            logger.warning("Invalid password, username: %s", login_id)
            raise UnauthenticatedException("Invalid username or password")

        return user

    @abstractmethod
    async def _complete_login(
            self,
            request: Request,
            response: Response,
            user: User,
            user_service: UserService,
            options: dict[str, Any],
    ) -> dict[str, Any]:
        raise NotImplementedError(f"The {self.__class__.__name__!r} transport doesn't issue login credentials.")

    async def password_login(
            self,
            form_data: OAuth2PasswordRequestForm,
            user_service: UserService,
            *,
            request: Request,
            response: Response,
            options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        user = await self._authenticate_password(
            form_data.username,
            form_data.password,
            user_service,
            request=request,
        )

        return await self._complete_login(
            request,
            response,
            user,
            user_service,
            options or {},
        )

    @abstractmethod
    async def authenticate(
            self,
            auth_context: AuthContext,
    ) -> Principal | None:
        raise NotImplementedError(f"The {self.__class__.__name__!r} transport doesn't implement authenticate method.")
