from collections.abc import Sequence

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.platform.database.base import Base


class BaseRepository[
    ModelType: Base,
    CreateSchemaType: BaseModel,
    UpdateSchemaType: BaseModel,
]:
    def __init__(
            self,
            model_class: type[ModelType],
            db_session: AsyncSession | None = None,
    ):
        self._model_class = model_class
        self._db_session = db_session

    async def create(
            self,
            db_session: AsyncSession,
            create_schema: CreateSchemaType,
            **extra_values,
    ) -> ModelType:
        """
        Create a new record in the database.

        Args:
            db_session (AsyncSession): The database session.
            create_schema (CreateSchemaType): The schema for creating the record.
            **extra_values: Server-computed column values applied on top of the
                schema, for columns the input schema deliberately does not carry.

        Note:
            This is the only channel that can set a column a schema omits, so
            callers must never populate ``extra_values`` from request data.

        Returns:
            ModelType: The created record.
        """
        db_session = db_session or self._db_session

        create_data = create_schema.model_dump()
        db_obj = self._model_class(**create_data, **extra_values)

        db_session.add(db_obj)
        await db_session.flush()
        await db_session.refresh(db_obj)

        return db_obj

    async def get(
            self,
            db_session: AsyncSession,
            *args,
            **kwargs,
    ) -> ModelType | None:
        """
        Get a record.

        Args:
            db_session (AsyncSession): The database session.
            *args: Filter criteria. (e.g: .filter(User.name == "Alice", User.age > 18), operator overload)
            **kwargs: Filter equal conditions. (e.g: .filter_by(name="Alice", age=18)

        Returns:
            ModelType | None: The record if found, otherwise None.
        """
        db_session = db_session or self._db_session

        stmt = select(self._model_class).filter(*args).filter_by(**kwargs)
        result = await db_session.execute(stmt)
        return result.scalars().first()

    async def get_all(
            self,
            db_session: AsyncSession,
            *args,
            **kwargs,
    ) -> Sequence[ModelType]:
        """
        Get all records that match the given criteria.

        Args:
            db_session (AsyncSession): The database session.
            *args: Filter criteria. (e.g: .filter(User.name == "Alice", User.age > 18))
            **kwargs: Filter equal conditions. (e.g: .filter_by(name="Alice", age=18)

        Returns:
            Sequence[ModelType]: The list of records.
        """
        db_session = db_session or self._db_session

        stmt = select(self._model_class).filter(*args).filter_by(**kwargs)
        result = await db_session.execute(stmt)
        return result.scalars().all()

    async def get_multi(
            self,
            db_session: AsyncSession,
            *args,
            offset: int = 0,
            limit: int = 20,
            **kwargs,
    ) -> Sequence[ModelType]:
        """
        Get multiple records that match the given criteria.

        Args:
            db_session (AsyncSession): The database session.
            *args: Filter criteria. (e.g: .filter(User.name == "Alice", User.age > 18))
            offset (int): The offset for pagination.
            limit (int): The limit for pagination.
            **kwargs: Filter equal conditions. (e.g: .filter_by(name="Alice", age=18)

        Returns:
            list[ModelType]: The list of records.
        """
        db_session = db_session or self._db_session

        stmt = (
            select(self._model_class)
            .filter(*args)
            .filter_by(**kwargs)
            .offset(offset)
            .limit(limit)
        )
        result = await db_session.execute(stmt)
        return result.scalars().all()

    async def update(
            self,
            db_session: AsyncSession,
            *,
            update_schema: UpdateSchemaType,
            db_obj: ModelType | None = None,
            **kwargs,
    ) -> ModelType | None:
        """
        Update a record.

        Args:
            db_session (AsyncSession): The database session.
            update_schema (UpdateSchemaType): The schema for updating the record.
            db_obj (ModelType | None): The record to update.
            **kwargs: Filter equal conditions. (e.g: .filter_by(name="Alice", age=18)

        Returns:
            ModelType | None: The updated record if found, otherwise None.
        """
        db_session = db_session or self._db_session

        db_obj = db_obj or await self.get(db_session, **kwargs)

        if db_obj is not None:
            update_data = update_schema.model_dump(exclude_unset=True)

            for field, value in update_data.items():
                if hasattr(db_obj, field):
                    setattr(db_obj, field, value)

            await db_session.flush()
            await db_session.refresh(db_obj)

        return db_obj

    async def exists(
            self,
            db_session: AsyncSession,
            *args,
            **kwargs,
    ) -> bool:
        db_session = db_session or self._db_session

        return await self.get(db_session, *args, **kwargs) is not None

    async def delete(
            self,
            db_session: AsyncSession,
            *args,
            db_obj: ModelType | None = None,
            **kwargs,
    ):
        db_session = db_session or self._db_session

        db_obj = db_obj or await self.get(db_session, *args, **kwargs)

        await db_session.delete(db_obj)
        await db_session.flush()

        return db_obj
