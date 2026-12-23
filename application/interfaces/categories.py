from abc import abstractmethod
from typing import Protocol
from uuid import UUID

from domain.entities import CategoryDM


class CategoryCreator(Protocol):
    @abstractmethod
    async def save(
        self,
        category: CategoryDM
    ) -> CategoryDM:
        ...

class CategoryUpdater(Protocol):
    @abstractmethod
    async def update(
        self,
        user_id: UUID,
        uuid: UUID,
        category: CategoryDM
    ) -> str | None:
        ...

class CategoryDeleter(Protocol):
    @abstractmethod
    async def del_by_uuid(
        self,
        uuid: UUID,
        user_id: UUID
    ) -> str | None:
        ...

class CategoryReader(Protocol):
    @abstractmethod
    async def read_by_category(
        self,
        user_id: UUID,
        category_id: UUID
    ) -> CategoryDM | None:
        ...

class AllCategoryReader(Protocol):
    @abstractmethod
    async def read_all(
            self,
            user_id: UUID
    ) -> list[CategoryDM]:
        ...