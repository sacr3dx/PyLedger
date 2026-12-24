from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select
from application.interfaces.categories import (
    CategoryCreator,
    CategoryDeleter
)
from domain.entities import CategoryDM
from domain.exceptions import CategoryInUseError
from infrastructure.database.models import CategoriesModel, TransactionsModel


class CategoryGateway(
    CategoryCreator,
    CategoryDeleter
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

    async def del_by_uuid(
        self,
        user_id: UUID,
        uuid: UUID
    ) -> str | None:
        transaction_in_use = await self._session.execute(
            select(TransactionsModel)
            .where(
                TransactionsModel.user_id == user_id,
                TransactionsModel.category_id == uuid
            )
        )

        if transaction_in_use.first() is not None:
            raise CategoryInUseError

        result = await self._session.execute(
            delete(CategoriesModel)
            .where(
                CategoriesModel.id == uuid,
                CategoriesModel.user_id == user_id,
            )
            .returning(CategoriesModel.id)

        )
        if result.scalar_one_or_none() is None:
            return None

        await self._session.commit()

        return "Category has been deleted"