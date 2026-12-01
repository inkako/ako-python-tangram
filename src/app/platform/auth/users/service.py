from sqlalchemy.ext.asyncio import AsyncSession

from app.platform.auth.users.models import User
from app.platform.auth.users.repository import get_user_repo
from app.platform.auth.users.schemas import UserCreateSchema
from app.platform.exception.exceptions import DuplicateValueException
from app.platform.repository.base import BaseRepository
from app.platform.util import get_password_hash


class UserService:
    def __init__(self, repository: BaseRepository):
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
    ) -> User:
        """
        Create a new user.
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

        # Hash the password
        user_create_schema.password = get_password_hash(user_create_schema.password)

        created_user = await self.user_repo.create(db_session, user_create_schema)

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
