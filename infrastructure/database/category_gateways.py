from sqlalchemy.ext.asyncio import AsyncSession
from application.interfaces.categories import (
    CategoryCreator
)
from domain.entities import CategoryDM
from infrastructure.database.models import CategoriesModel


class CategoryGateway(
    CategoryCreator
):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(
        self,
        category: CategoryDM
    ) -> CategoryDM:
        model=CategoriesModel(
            id=category.id,
            user_id=category.user_id,
            name=category.name,
            type=category.type
        )
        self._session.add(model)
        await self._session.commit()

        return category