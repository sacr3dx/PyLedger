from datetime import datetime, date
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from pydantic import EmailStr


@dataclass(slots=True)
class UserCreateDTO:
    username: str
    email: EmailStr
    hashed_password: str

@dataclass(slots=True)
class UserLoginDTO:
    email: EmailStr
    password: str

@dataclass(slots=True)
class UserDTO:
    id: UUID
    username: str
    email: str

@dataclass(slots=True)
class CategoryDTO:
    name: str
    type: str

@dataclass(slots=True)
class TransactionDTO:
    category_id: UUID
    amount: Decimal
    description: str | None
    date: datetime

@dataclass(slots=True)
class TransactionFiltersDTO:
    date_from: date | None = None
    date_to: date | None = None
    category_ids: list[UUID] | None = None