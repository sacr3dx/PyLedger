from abc import abstractmethod
from typing import Protocol

from uuid import UUID

from domain.entities import UserDM

class AuthPasswordHasher(Protocol):
    @abstractmethod
    def hash(
            self,
            password: str
    ) -> str:
        ...

    @abstractmethod
    def verify(
            self,
            password: str,
            hashed_password: str
    ) -> bool:
        ...

class UserReader(Protocol):
    @abstractmethod
    async def read_by_email(
            self,
            email: str
    ) -> UserDM | None:
        ...

class UserCreator(Protocol):
    @abstractmethod
    async def create(
            self,
            user: UserDM
    ) -> str:
        ...

class UserLogin(Protocol):
    @abstractmethod
    async def login(
            self,
            user_id: UUID
    ) -> str:
        ...

class SessionReader(Protocol):
    @abstractmethod
    async def get_user_id(
            self,
            session_id: str
    ) -> UUID | None:
        ...

class UserLogout(Protocol):
    @abstractmethod
    async def logout(
            self,
            session_id: str
    ) -> str:
        ...