from app.platform.auth.users.models import User
from app.platform.auth.users.schemas import UserCreateSchema, UserUpdateSchema
from app.platform.repository import BaseRepository


class UserRepository(BaseRepository[User, UserCreateSchema, UserUpdateSchema]):
    def __init__(self, session):
        super().__init__(User, session)
