from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from application.interfaces.auth import UserCreator, UserReader
from domain.entities import UserDM
from infrastructure.database.models import UsersModel


class AuthGateway(UserCreator, UserReader):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
            self,
            user: UserDM
    ) -> str:
        model = UsersModel(
            id=user.id,
            username=user.username,
            email=user.email,
            hashed_password=user.hashed_password,
            created_at=user.created_at
        )
        self._session.add(model)
        await self._session.commit()
        return "User has registered"

    async def read_by_email(
            self,
            email: str
    ) -> UserDM | None:
        result = await self._session.execute(
            select(UsersModel)
            .where(UsersModel.email == email)
        )

        model = result.scalar_one_or_none()

        if model is None:
            return None

        return UserDM(
            id=model.id,
            username=model.username,
            email=model.email,
            hashed_password=model.hashed_password,
            created_at=model.created_at
        )
