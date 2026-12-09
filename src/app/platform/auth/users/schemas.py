from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreateSchema(BaseModel):
    """Public registration input.

    Privilege and lifecycle columns (``is_superuser``, ``token_version``,
    ``account_status``) are absent by design, and ``extra="forbid"`` turns a
    client that sends them anyway into a visible 422 rather than a silent
    no-op. Such columns are set by ``UserService`` instead.
    """

    model_config = ConfigDict(extra="forbid")

    name: Annotated[str, Field(min_length=1, max_length=100)]
    email: Annotated[EmailStr, Field(min_length=1, max_length=254)]
    phone: Annotated[str, Field(min_length=1, max_length=20)]
    username: Annotated[str, Field(min_length=1, max_length=30)]
    password: Annotated[str, Field(min_length=8, max_length=100)]


class UserUpdateSchema(BaseModel):
    """Public profile-update input.

    Same rule as ``UserCreateSchema``: never add a privilege column here.
    ``BaseRepository.update`` assigns whatever this schema dumps straight onto
    the ORM object, so a field added here becomes client-writable.
    """

    model_config = ConfigDict(extra="forbid")
