import datetime
from uuid import UUID

from application.dto import TransactionDTO, TransactionFiltersDTO, TransactionPageDTO
from application.interfaces import categories, transactions
from domain.entities import TransactionDM
from domain.exceptions import CategoryNotFoundError, InvalidDateRangeError


class AddTransactionInteractor:
    def __init__(
        self,
        add_transaction: transactions.TransactionCreator,
        category_reader: categories.CategoryReader,
        generate_uuid: transactions.GenerateUUID,
    ) -> None:
        self._add_transaction = add_transaction
        self._category_reader = category_reader
        self._generate_uuid = generate_uuid

    async def __call__(
        self,
        user_id: UUID,
        dt: TransactionDTO,
    ) -> TransactionDM:

        category = await self._category_reader.read_by_uuid(
            user_id=user_id,
            category_id=dt.category_id,
        )

        if category is None:
            raise ValueError("Category not found")

        transaction = TransactionDM(
            id=self._generate_uuid(),
            user_id=user_id,
            category_id=dt.category_id,
            amount=dt.amount,
            description=dt.description,
            date=datetime.datetime.now(),
        )

        return await self._add_transaction.save(transaction)


class ReadTransactionInteractor:
    def __init__(
            self,
            read_transaction: transactions.TransactionReader
    ) -> None:
        self._read_transaction = read_transaction

    async def __call__(
            self,
            user_id: UUID,
            uuid: UUID
    ) -> TransactionDM | None:
        return await self._read_transaction.read_by_uuid(user_id, uuid)


class DeleteTransactionInteractor:
    def __init__(
            self,
            delete_transaction: transactions.TransactionDeleter
    ) -> None:
        self._delete_transaction = delete_transaction

    async def __call__(
            self,
            user_id: UUID,
            uuid: UUID
    ) -> str | None:
        return await self._delete_transaction.del_by_uuid(user_id, uuid)


class UpdateTransactionInteractor:
    def __init__(
            self,
            update_transaction: transactions.TransactionUpdater,
            category_reader: categories.CategoryReader,
    ) -> None:
        self._update_transaction = update_transaction
        self._category_reader = category_reader

    async def __call__(
            self,
            user_id: UUID,
            uuid: UUID,
            dt: TransactionDTO
    ) -> str | None:
        category = await self._category_reader.read_by_uuid(
            user_id=user_id,
            category_id=dt.category_id,
        )
        if category is None:
            raise CategoryNotFoundError()

        transaction = TransactionDM(
            id=uuid,
            user_id=user_id,
            category_id=dt.category_id,
            amount=dt.amount,
            description=dt.description,
            date=dt.date,
        )

        return await self._update_transaction.update(user_id, uuid, transaction)


class AllReadTransactionInteractor:
    def __init__(
            self,
            all_read_transaction: transactions.AllTransactionReader
    ) -> None:
        self._all_read_transaction = all_read_transaction

    async def __call__(
            self,
            user_id: UUID,
            filters: TransactionFiltersDTO
    ) -> TransactionPageDTO:
        if (
            filters.date_from is not None
            and filters.date_to is not None
            and filters.date_from > filters.date_to
        ):
            raise InvalidDateRangeError()

        return await self._all_read_transaction.read_all(user_id, filters)
