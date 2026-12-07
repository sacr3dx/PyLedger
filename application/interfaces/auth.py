from abc import abstractmethod
from typing import Protocol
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

class UserCreator(Protocol):
    @abstractmethod
    async def create(
            self,
            user: UserDM
    ) -> str:
        ...

# class UserLogin(Protocol):
#     @abstractmethod
#     async def login(
#             self,
#             user: UserDM
#     ):