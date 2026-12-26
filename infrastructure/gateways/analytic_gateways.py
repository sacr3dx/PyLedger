from decimal import Decimal
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from application.interfaces.analytics import (
    BalanceReader
)
from domain.enums import CategoryType
from infrastructure.database.models import TransactionsModel, CategoriesModel


class AnalyticGateway(
    BalanceReader
):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def balance(
            self,
            user_id: UUID,
    ) -> Decimal:
        stmt = (
            select(
                func.coalesce(
                    func.sum(TransactionsModel.amount)
                    .filter(CategoriesModel.type == CategoryType.INCOME),
                    0
                ),
                func.coalesce(
                    func.sum(TransactionsModel.amount)
                    .filter(CategoriesModel.type == CategoryType.EXPENSE),
                    0
                )
            )
            .select_from(TransactionsModel)
            .join(
                CategoriesModel,
                CategoriesModel.id == TransactionsModel.category_id
            )
            .where(
                TransactionsModel.user_id == user_id,
            )
        )

        result = await self._session.execute(stmt)
        income, expense = result.one()


        return income - expense