from typing import Annotated

from fastapi import Depends

from app.platform.auth.users.repository import UserRepository
from app.platform.auth.users.service import UserService
from app.platform.dependency import AsyncSessionDep


def get_user_service(self, db_session: AsyncSessionDep) -> UserService:
    return UserService(UserRepository(db_session))


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
