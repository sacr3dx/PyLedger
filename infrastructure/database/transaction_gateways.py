from datetime import timezone, timedelta
from uuid import UUID

from sqlalchemy import select, delete, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from application.dto import TransactionFiltersDTO, TransactionPageDTO
from application.interfaces.transactions import (
    AllTransactionReader,
    TransactionCreator,
    TransactionDeleter,
    TransactionReader,
    TransactionUpdater
)

from application.interfaces.auth import UserCreator, UserReader
from domain import entities
from domain.entities import UserDM
from infrastructure.database.models import TransactionsModel, UsersModel


class TransactionGateway(
    TransactionCreator,
    TransactionReader,
    AllTransactionReader,
    TransactionUpdater,
    TransactionDeleter,
    UserCreator,
    UserReader
):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(
        self,
        transaction: entities.TransactionDM
    ) -> entities.TransactionDM:
        model = TransactionsModel(
            id=transaction.id,
            user_id=transaction.user_id,
            category_id=transaction.category_id,
            amount=transaction.amount,
            description=transaction.description,
            date=transaction.date
        )
        self._session.add(model)
        await self._session.commit()

        return transaction


    async def read_by_uuid(
        self,
        user_id: UUID,
        uuid: UUID
    ) -> entities.TransactionDM | None:
        result = await self._session.execute(
            select(TransactionsModel)
            .where(
                TransactionsModel.id == uuid,
                TransactionsModel.user_id == user_id
            )
        )

        model = result.scalar_one_or_none()

        if model is None:
            return None

        return entities.TransactionDM(
            id=model.id,
            user_id=model.user_id,
            category_id=model.category_id,
            amount=model.amount,
            description=model.description,
            date=model.date
        )


    async def del_by_uuid(
        self,
        user_id: UUID,
        uuid: UUID
    ) -> str | None:
        result = await self._session.execute(
            delete(TransactionsModel)
            .where(
                TransactionsModel.id == uuid,
                TransactionsModel.user_id == user_id
            )
            .returning(TransactionsModel.id)
        )


        if result.scalar_one_or_none() is None:
            return None

        await self._session.commit()

        return "Transaction has been deleted"


    async def update(
        self,
        user_id: UUID,
        uuid: UUID,
        transaction: entities.TransactionDM
    ) -> str | None:
        date = transaction.date
        if date.utcoffset() is not None:
            date = date.astimezone(timezone.utc).replace(tzinfo=None)

        result = await self._session.execute(
            update(TransactionsModel)
            .where(
                TransactionsModel.id == uuid,
                TransactionsModel.user_id == user_id
            )
            .values(
                amount=transaction.amount,
                description=transaction.description,
                date=date
            )
            .returning(TransactionsModel.id)
        )

        if result.scalar_one_or_none() is None:
            return None

        await self._session.commit()
        return "Transaction has been updated"


    async  def read_all(
        self,
        user_id: UUID,
        filters: TransactionFiltersDTO
    ) -> TransactionPageDTO:
        stmt = select(TransactionsModel).where(
                TransactionsModel.user_id == user_id
            )

        if filters.date_from is not None:
            stmt = stmt.where(
                TransactionsModel.date >= filters.date_from
            )

        if filters.date_to is not None:
            stmt = stmt.where(
                TransactionsModel.date < filters.date_to + timedelta(days=1)
            )

        if filters.category_ids:
            stmt = stmt.where(
                TransactionsModel.category_id.in_(filters.category_ids)
            )

        count_result = await self._session.execute(select(func.count()).select_from(
            stmt.subquery()
        ))
        total = count_result.scalar_one()

        stmt = (
            stmt
            .order_by(TransactionsModel.date.desc(), TransactionsModel.id.desc())
            .limit(filters.limit)
            .offset(filters.offset)
        )

        result = await self._session.execute(stmt)

        rows = result.scalars().all()

        transactions=[
            entities.TransactionDM(
                id=row.id,
                user_id=row.user_id,
                category_id=row.category_id,
                amount=row.amount,
                description=row.description,
                date=row.date
            ) for row in rows
        ]

        return TransactionPageDTO(
            items=transactions,
            total=total,
            limit=filters.limit,
            offset=filters.offset
        )

    async def create(
            self,
            user: entities.UserDM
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
            .where(UsersModel.email==email)
        )

        model = result.scalar_one_or_none()

        if model is None:
            return None

        return entities.UserDM(
            id=model.id,
            username=model.username,
            email=model.email,
            hashed_password=model.hashed_password,
            created_at=model.created_at
        )