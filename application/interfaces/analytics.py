from abc import abstractmethod
from decimal import Decimal
from typing import Protocol

from uuid import UUID


class BalanceReader(Protocol):
    @abstractmethod
    async def balance(
            self,
            user_id: UUID,
    ) -> Decimal:
        ...