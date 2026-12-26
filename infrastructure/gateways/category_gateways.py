from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select, update
from application.interfaces.categories import (
    CategoryCreator,
    CategoryDeleter, CategoryReader
)
from domain.entities import CategoryDM
from domain.enums import CategoryType
from domain.exceptions import CategoryInUseError
from infrastructure.database.models import CategoriesModel, TransactionsModel


class CategoryGateway(
    CategoryCreator,
    CategoryDeleter,
    CategoryReader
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

    async def read_by_uuid(
        self,
        user_id: UUID,
        category_id: UUID
    ) -> CategoryDM | None:
        result = await self._session.execute(
            select(CategoriesModel).where(
                CategoriesModel.id == category_id,
                CategoriesModel.user_id == user_id
            )
        )

        model = result.scalar_one_or_none()

        if model is None:
            return None

        return CategoryDM(
            id=model.id,
            user_id=model.user_id,
            name = model.name,
            type = CategoryType(model.type)
        )

    async  def read_all(
        self,
        user_id: UUID
    ) -> list[CategoryDM]:
        result = await self._session.execute(
            select(CategoriesModel).where(CategoriesModel.user_id == user_id)
        )

        rows = result.scalars().all()
        if not rows:
            return []

        categories=[
            CategoryDM(
                id=row.id,
                user_id=row.user_id,
                name=row.name,
                type=row.type
            ) for row in rows
        ]

        return categories

    async def update(
        self,
        user_id: UUID,
        uuid: UUID,
        category: CategoryDM
    ) -> str | None:
        result = await self._session.execute(
            update(CategoriesModel)
            .where(
                CategoriesModel.id == uuid,
                CategoriesModel.user_id == user_id
            )
            .values(
                name=category.name,
                type=CategoryType(category.type)
            )
            .returning(CategoriesModel.id)
        )

        if result.scalar_one_or_none() is None:
            return None

        await self._session.commit()
        return "Category has been updated"
