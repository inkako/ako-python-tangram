from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Integer, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.platform.constant.enums import AccountStatusEnum
from app.platform.database.base import Base, SoftDeletionMixin, TimestampMixin


class User(TimestampMixin, SoftDeletionMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
        nullable=False,
        init=False,
    )
    username: Mapped[str] = mapped_column(
        String(30),
        index=True,
        unique=True,
        nullable=False,
        init=True,
    )
    password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        init=True,
    )
    phone: Mapped[str] = mapped_column(
        String(20),
        index=True,
        unique=True,
        nullable=False,
        init=True,
    )
    email: Mapped[str] = mapped_column(
        String(254),
        index=True,
        unique=True,
        nullable=False,
        init=True,
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        init=True,
    )
    is_superuser: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        init=True,
    )
    token_version: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        init=True,
    )
    account_status: Mapped[AccountStatusEnum] = mapped_column(
        SmallInteger,
        default=AccountStatusEnum.ACTIVE,
        nullable=False,
        init=True,
    )
    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        init=False,
    )
    password_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        init=False,
    )
    is_email_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=True,
        init=False,
    )
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        init=False,
    )
    is_phone_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=True,
        init=False,
    )
    phone_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        init=False,
    )
    failed_login_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        init=False,
    )
    locked_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        init=False,
    )
