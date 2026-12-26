from decimal import Decimal
from uuid import UUID

from application.interfaces import analytics

class ReadBalanceInteractor:
    def __init__(
            self,
            read_balance: analytics.BalanceReader
    ) -> None:
        self._read_balance = read_balance

    async def __call__(
            self,
            user_id: UUID
    ) -> Decimal:
        return await self._read_balance.balance(user_id)