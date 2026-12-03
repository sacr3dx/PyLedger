from abc import abstractmethod
from typing import Protocol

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