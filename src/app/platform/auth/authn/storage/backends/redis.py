from collections.abc import Callable
from typing import Any, override

from pydantic import BaseModel
from redis import WatchError
from redis.asyncio import Redis

from app.platform.auth.authn.storage.base import StorageBackend


class RedisStore[T: BaseModel](StorageBackend[T]):
    def __init__(
            self,
            host: str,
            port: int,
            db: int | None,
            username: str | None = None,
            password: str | None = None,
            socket_timeout: float | None = None,
            max_connections: int | None = None,
    ):
        self.client = Redis(
            host=host,
            port=port,
            db=db,
            username=username,
            password=password,
            socket_timeout=socket_timeout,
            max_connections=max_connections,
        )

    @override
    async def set(
            self,
            key: str,
            data: Any,
            expiration: int,
    ) -> Any:
        payload = data
        if isinstance(data, BaseModel):
            payload = data.model_dump_json().encode("utf-8")
        await self.client.set(key, payload, ex=expiration)

    @override
    async def get(
            self,
            key: str,
            model_class: type[T] | None = None,
    ) -> BaseModel | str | None:
        raw = await self.client.get(key)
        if raw is None:
            return None
        if model_class is not None and issubclass(model_class, BaseModel):
            return model_class.model_validate_json(raw)
        return raw.decode("utf-8")

    @override
    async def delete(
            self,
            key: str,
    ) -> int:
        return await self.client.delete(key)

    @override
    async def sadd(
            self,
            key: str,
            member: Any,
            expiration: int,
    ):
        if isinstance(member, BaseModel):
            member = member.model_dump_json().encode("utf-8")
        async with self.client.pipeline(transaction=True) as pipe:
            pipe.sadd(key, member)
            pipe.expire(key, expiration, nx=True)
            pipe.expire(key, expiration, gt=True)
            await pipe.execute()

    @override
    async def smembers(self, key: str, model_class: type[T] | None = None) -> list[Any]:
        members = await self.client.smembers(key)
        if model_class is not None and issubclass(model_class, BaseModel):
            return [model_class.model_validate_json(m) for m in members]
        return [m.decode("utf-8") for m in members]

    @override
    async def srem(
            self,
            key: str,
            member: Any,
    ) -> int:
        if isinstance(member, BaseModel):
            member = member.model_dump_json().encode("utf-8")
        return await self.client.srem(key, member)

    @override
    async def modify(
            self,
            key: str,
            model_class: type[T],
            change: Callable[[T], None],
            reset_expiration: bool = True,
            expiration: int | None = None,
    ) -> T | None:
        async with self.client.pipeline(transaction=True) as pipe:
            #
            while True:
                try:
                    await pipe.watch(key)
                    raw = await pipe.get(key)
                    if raw is None:
                        return None
                    data = model_class.model_validate_json(raw)
                    change(data)
                    pipe.multi()
                    if reset_expiration:
                        pipe.set(key, data.model_dump_json().encode("utf-8"), ex=expiration)
                    else:
                        pipe.set(key, data.model_dump_json().encode("utf-8"))
                    await pipe.execute()
                    break
                except WatchError:
                    continue
            return data

    @override
    async def extend(self, key: str, expiration: int) -> bool:
        return await self.client.expire(key, expiration)

    @override
    async def ping(self) -> bool:
        """Check if the store is available.

        Returns:
            True if the store is available, False otherwise.
        """
        try:
            result = await self.client.ping()  # type: ignore[misc]
            return bool(result)
        except Exception:
            return False

    @override
    async def close(self):
        await self.client.aclose()
