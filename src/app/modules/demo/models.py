from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.platform.database.base import Base, SoftDeletionMixin, TimestampMixin, UUIDMixin


class Demo(UUIDMixin, TimestampMixin, SoftDeletionMixin, Base):
    __tablename__ = "demo"

    column_1: Mapped[str] = mapped_column(
        String(20),
        index=True,
        unique=True,
        nullable=False,
        init=True,
    )
