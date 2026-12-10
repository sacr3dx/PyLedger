from secrets import token_urlsafe
from uuid import UUID

from redis.asyncio import Redis

from application.interfaces.auth import UserLogin, SessionReader, UserLogout


class RedisGateway(
    UserLogin,
    SessionReader,
    UserLogout
):
    def __init__(self, redis_client: Redis) -> None:
        self._redis = redis_client

    async def login(
            self,
            user_id: UUID
    ) -> str:
        session_id = token_urlsafe(32)
        await self._redis.setex(
            name=f"session:{session_id}",
            time=3600,
            value=str(user_id)
        )
        return session_id

    async def get_user_id(
            self,
            session_id: str
    ) -> UUID | None:
        value = await self._redis.get(f"session:{session_id}")
        if value is None:
            return None

        if isinstance(value, bytes):
            value = value.decode("utf-8")

        return UUID(value)

    async def logout(
            self,
            session_id: str
    ) -> str:
        await self._redis.delete(f"session:{session_id}")

        return "User has logout"