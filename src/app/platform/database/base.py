import uuid
from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, MetaData, Uuid, false, func
from sqlalchemy.orm import DeclarativeBase, Mapped, MappedAsDataclass, mapped_column


class Base(DeclarativeBase, MappedAsDataclass):
    """Base class for all database models with comprehensive functionality.

    This base class combines SQLAlchemy's DeclarativeBase with MappedAsDataclass
    to provide a powerful foundation for all database models in the application.

    Features:
    - Automatic dataclass generation from SQLAlchemy models
    - Type-safe model definitions with Mapped annotations
    - Consistent model structure across the application
    - Built-in serialization capabilities
    - Integration with modern SQLAlchemy patterns

    Note:
        All database models should inherit from this base class to ensure
        consistent behavior and apis to shared functionality.

        The MappedAsDataclass mixin automatically generates dataclass
        methods (__init__, __repr__, __eq__, etc.) based on the model's
        mapped columns.

    Example:
        ```python
        from sqlalchemy.orm import Mapped, mapped_column
        from sqlalchemy import String, Integer

        class User(Base):
            __tablename__ = "users"

            id: Mapped[int] = mapped_column(Integer, primary_key=True)
            name: Mapped[str] = mapped_column(String(100))
            email: Mapped[str] = mapped_column(String(255), unique=True)

        # Usage
        user = User(name="John Doe", email="john@example.com")
        ```

    Constraint ownership:
        Column-level rules split in two, and only one half belongs here.

        - *Invariants* (``nullable=False``, uniqueness, foreign keys) are schema
          concerns. Every write path must satisfy them -- ORM, raw SQL, a seed
          script, a data migration or a hand-run statement -- and the database
          is the only place that sees all of them.
        - *Policy* (what value a column defaults to) is a business concern.
          Express it with a Python-side ``default=`` and leave the ``DEFAULT``
          clause out of the DDL, so the model and the schema stay in agreement
          and ``--autogenerate`` stays quiet.

        The single exception is a value only the server can authoritatively
        produce, such as the row-creation timestamp below.
    """
    metadata = MetaData(naming_convention={
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
        "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    })


class UUIDMixin:
    """Mixin to add UUID primary key to database models.

    This mixin provides a standardized UUID primary key for all database models,
    ensuring consistent identification across the application.

    Features:
    - UUID4 primary key generation
    - Automatic initialization exclusion
    - Dialect-agnostic UUID storage via SQLAlchemy's generic :class:`.Uuid`
      type (native ``UUID`` on PostgreSQL, ``CHAR(32)`` elsewhere)
    - Consistent identification across services

    Attributes:
        uuid: The UUID primary key field with automatic generation.

    Note:
        The value is generated application-side by ``uuid.uuid4()``, so no
        database function is required at INSERT time. A server-side default
        such as PostgreSQL's ``gen_random_uuid()`` was deliberately dropped:
        it is not portable (MySQL and SQLite have no equivalent function), and
        it would leave the schema carrying a vendor-specific assumption the
        rest of this mixin avoids.

        The field is excluded from dataclass initialization (init=False)
        to prevent manual UUID assignment during model creation.

    Example:
        ```python
        from sqlalchemy.orm import DeclarativeBase

        class MyModel(UUIDMixin, DeclarativeBase):
            name: Mapped[str] = mapped_column(String(100))

        # Usage
        model = MyModel(name="example")
        # model.uuid is automatically generated
        ```
    """

    uuid: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
        init=False,
    )


class TimestampMixin:
    """Mixin for adding created_at and updated_at timestamp columns.

    This mixin provides automatic timestamp tracking for database models,
    recording when records are created and last updated with timezone-aware
    datetime values.

    Features:
    - Automatic creation timestamp
    - Automatic update timestamp tracking
    - Timezone-aware datetime storage
    - UTC timezone standardization
    - Dataclass integration with init exclusion

    Attributes:
        created_at: Timestamp when the record was created.
        updated_at: Timestamp when the record was last updated.

    Note:
        Both timestamps use UTC timezone for consistency across different
        deployment environments. The created_at field is never null, while
        updated_at can be null for newly created records.

        The timestamps are excluded from dataclass initialization (init=False)
        to prevent manual timestamp manipulation during model creation.

        For automatic updated_at tracking, you may need to implement
        update triggers or handle updates in your application logic.

    Example:
        ```python
        from sqlalchemy.orm import DeclarativeBase

        class MyModel(TimestampMixin, DeclarativeBase):
            name: Mapped[str] = mapped_column(String(100))

        # Usage
        model = MyModel(name="example")
        # model.created_at and model.updated_at are automatically set
        ```
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
        nullable=False,
        init=False,
    )

    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        onupdate=lambda: datetime.now(UTC),
        nullable=True,
        init=False,
    )


class SoftDeletionMixin:
    """Mixin to add soft delete functionality to database models.

    This mixin provides soft deletion capabilities, allowing records to be
    marked as deleted without actually removing them from the database.
    This is useful for audit trails, data recovery, and maintaining
    referential integrity.

    Features:
    - Soft delete with timestamp tracking
    - Boolean flag for quick deletion checks
    - Audit trail preservation
    - Data recovery capabilities
    - Referential integrity maintenance

    Attributes:
        deleted_at: Timestamp when the record was softly deleted.
        is_deleted: Boolean flag indicating if the record is deleted.

    Note:
        The deleted_at timestamp is nullable and only set when a record
        is softly deleted. The is_deleted boolean provides a quick way to
        check deletion status without null checks.

        Both fields are excluded from dataclass initialization (init=False)
        to prevent manual deletion state manipulation during model creation.

        You'll need to implement query filters to exclude soft-deleted
        records in your application logic unless you specifically want
        to include them.

    Example:
        ```python
        from sqlalchemy.orm import DeclarativeBase

        class MyModel(SoftDeleteMixin, DeclarativeBase):
            name: Mapped[str] = mapped_column(String(100))

        # Usage
        model = MyModel(name="example")

        # Soft delete
        model.deleted_at = datetime.now(UTC)
        model.is_deleted = True

        # Query active records
        active_records = session.query(MyModel).filter(MyModel.is_deleted == False)
        ```
    """
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        init=False,
    )

    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        init=False,
    )
