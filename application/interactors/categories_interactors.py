from uuid import UUID

from application.dto import CategoryDTO
from application.interfaces import categories, transactions
from domain.entities import CategoryDM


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
