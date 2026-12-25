import datetime

from application.interfaces import transactions, auth, categories
from application.dto import TransactionDTO, UserCreateDTO, CategoryDTO, TransactionFiltersDTO, TransactionPageDTO
from domain.entities import TransactionDM, UserDM, CategoryDM
from uuid import UUID

from domain.exceptions import InvalidDateRangeError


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
            update_transaction: transactions.TransactionUpdater
    ) -> None:
        self._update_transaction = update_transaction

    async def __call__(
            self,
            user_id: UUID,
            uuid: UUID,
            dt: TransactionDTO
    ) -> str | None:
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

class CreateUserInteractor:
    def __init__(
            self,
            create_user: auth.UserCreator,
            generate_uuid: transactions.GenerateUUID,
            hash_password: auth.AuthPasswordHasher
    ) -> None:
        self._create_user = create_user
        self._generate_uuid = generate_uuid
        self._hash_password = hash_password

    async def __call__(
            self,
            dt: UserCreateDTO
    ) -> str:
        password = self._hash_password.hash(dt.hashed_password)

        user = UserDM(
            id=self._generate_uuid(),
            username=dt.username,
            email=dt.email,
            hashed_password=password,
            created_at=datetime.datetime.now()
        )

        return await self._create_user.create(user)

class LoginUserInteractor:
    def __init__(
            self,
            login_user: auth.UserLogin,
            user_reader: auth.UserReader,
            password_hasher: auth.AuthPasswordHasher
    ) -> None:
        self._login_user = login_user
        self._user_reader = user_reader
        self._password_hasher = password_hasher

    async def __call__(
            self,
            email: str,
            password: str
    ) -> str | None:
        user = await self._user_reader.read_by_email(email)
        if user is None:
            return None

        if not self._password_hasher.verify(password, user.hashed_password):
            return None

        return await self._login_user.login(user.id)

class LogoutUserInteractor:
    def __init__(
            self,
            logout_user: auth.UserLogout
    ) -> None:
        self._logout_user = logout_user

    async def __call__(
            self,
            session_id: str
    ) -> str:
        return await self._logout_user.logout(session_id)

class CreateCategoryInteractor:
    def __init__(
            self,
            add_category: categories.CategoryCreator,
            generate_uuid: transactions.GenerateUUID
    ) -> None:
        self._add_category = add_category
        self._generate_uuid = generate_uuid

    async def __call__(
            self,
            user_id: UUID,
            dt: CategoryDTO
    ) -> CategoryDM:

        category = CategoryDM(
            id=self._generate_uuid(),
            user_id=user_id,
            name=dt.name,
            type=dt.type
        )

        return await self._add_category.save(category)

class DeleteCategoryInteractor:
    def __init__(
            self,
            delete_category: categories.CategoryDeleter
    ) -> None:
        self._delete_category = delete_category

    async def __call__(
            self,
            user_id: UUID,
            uuid: UUID
    ) -> str | None:
        return await self._delete_category.del_by_uuid(user_id, uuid)

class ReadCategoryInteractor:
    def __init__(
            self,
            read_category: categories.CategoryReader
    ) -> None:
        self._read_category = read_category

    async def __call__(
            self,
            user_id: UUID,
            uuid: UUID
    ) -> CategoryDM | None:
        return await self._read_category.read_by_uuid(user_id, uuid)

class AllReadCategoryInteractor:
    def __init__(
            self,
            all_read_category: categories.AllCategoryReader
    ) -> None:
        self._all_read_category = all_read_category

    async def __call__(
            self,
            user_id: UUID
    ) -> list[CategoryDM]:
        return await self._all_read_category.read_all(user_id)

class UpdateCategoryInteractor:
    def __init__(
            self,
            update_category: categories.CategoryUpdater
    ) -> None:
        self._update_category = update_category

    async def __call__(
            self,
            user_id: UUID,
            uuid: UUID,
            dt: CategoryDTO
    ) -> str | None:
        category = CategoryDM(
            id=uuid,
            user_id=user_id,
            name=dt.name,
            type=dt.type
        )

        return await self._update_category.update(user_id, uuid, category)
