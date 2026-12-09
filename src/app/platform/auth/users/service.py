from sqlalchemy.ext.asyncio import AsyncSession

from app.platform.auth.users.models import User
from app.platform.auth.users.repository import get_user_repo
from app.platform.auth.users.schemas import UserCreateSchema, UserUpdateSchema
from app.platform.exception.exceptions import DuplicateValueException
from app.platform.repository.base import BaseRepository
from app.platform.util import get_password_hash


class UserService:
    def __init__(
            self,
            repository: BaseRepository[User, UserCreateSchema, UserUpdateSchema]
    ):
        self.user_repo = repository

    async def user_exists(
            self,
            db_session: AsyncSession,
            username: str,
    ) -> bool:
        """
        Check if a user exists.
        """
        return await self.user_repo.exists(db_session, username=username)

    async def create_user(
            self,
            db_session: AsyncSession,
            user_create_schema: UserCreateSchema,
            *,
            is_superuser: bool = False,
    ) -> User:
        """
        Create a new user.

        Args:
            db_session (AsyncSession): The database session.
            user_create_schema (UserCreateSchema): Validated registration input.
            is_superuser (bool): Grant administrator privileges.

        Note:
            ``is_superuser`` is keyword-only and is not a schema field, so it
            cannot reach this method through a request body. Only trusted
            callers (seed script, future admin endpoints) should pass ``True``.
        """
        username_exists = await self.user_repo.exists(db_session, username=user_create_schema.username)
        if username_exists:
            raise DuplicateValueException("Account already exists")

        email_exists = await self.user_repo.exists(db_session, email=user_create_schema.email)
        if email_exists:
            raise DuplicateValueException("Email already exists")

        phone_exists = await self.user_repo.exists(db_session, phone=user_create_schema.phone)
        if phone_exists:
            raise DuplicateValueException("Phone already exists")

        # Hash on a copy: the caller's schema still carries the plaintext it was
        # given, so it stays reusable and never leaks a hash through its logs.
        create_schema = user_create_schema.model_copy(
            update={"password": get_password_hash(user_create_schema.password)},
        )

        created_user = await self.user_repo.create(
            db_session,
            create_schema,
            is_superuser=is_superuser,
        )

        await db_session.commit()

        return created_user

    async def get(
            self,
            db_session: AsyncSession,
            username: str,
    ) -> User:
        return await self.user_repo.get(db_session, username=username)

    async def get_by_id(
            self,
            db_session: AsyncSession,
            user_id: int,
    ) -> User | None:
        return await self.user_repo.get(db_session, id=user_id)


user_repo = get_user_repo()
user_service = UserService(user_repo)


def get_user_service():
    return user_service
