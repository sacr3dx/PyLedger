from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Path, HTTPException
from uuid import UUID

from starlette.status import HTTP_404_NOT_FOUND

from application.dto import TransactionDTO
from application.interactors import AddTransactionInteractor, ReadTransactionInteractor, DeleteTransactionInteractor, \
    UpdateTransactionInteractor, AllReadTransactionInteractor
from domain.entities import TransactionDM

transaction_router = APIRouter(prefix="/transaction", route_class=DishkaRoute, tags=["Transaction_functions"])

#before JWT auth
def user_get() -> UUID:
    return UUID("11111111-1111-4111-8111-111111111111")

@transaction_router.post("/add_transaction")
async def add_transaction(
        data: TransactionDTO,
        interactor: FromDishka[AddTransactionInteractor]
) -> TransactionDM:

    dto = TransactionDTO(
        category_id=data.category_id,
        amount=data.amount,
        description=data.description,
        date=data.date
    )

    result = await interactor(
        user_id=user_get(),
        dt=dto)
    return result

@transaction_router.get("/{transaction_id:uuid}")
async def get_transaction(
        transaction_id: Annotated[UUID, Path(description="Transaction_ID", title="Transaction_ID")],
        interactor: FromDishka[ReadTransactionInteractor]
) -> TransactionDM:
    transaction_dm = await interactor(
        user_id=user_get(),
        uuid=transaction_id
    )

    if transaction_dm is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    return transaction_dm

@transaction_router.delete("/{transaction_id:uuid}")
async def delete_transaction(
        transaction_id: Annotated[UUID, Path(description="Transaction_ID", title="Transaction_ID")],
        interactor: FromDishka[DeleteTransactionInteractor]
) -> str:

    result = await interactor(
        user_id=user_get(),
        uuid=transaction_id
    )

    if result is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    return result

@transaction_router.patch("/{transaction_id:uuid}")
async def update_transaction(
        transaction_id: Annotated[UUID, Path(description="Transaction_ID", title="Transaction_ID")],
        data: TransactionDTO,
        interactor: FromDishka[UpdateTransactionInteractor]
) -> str:

    dto = TransactionDTO(
        category_id=data.category_id,
        amount=data.amount,
        description=data.description,
        date=data.date
    )

    result = await interactor(
        user_id=user_get(),
        uuid=transaction_id,
        dt=dto
    )

    if result is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    return result

@transaction_router.get("/all_transactions")
async def get_all_transactions(
        interactor: FromDishka[AllReadTransactionInteractor]
) -> list[TransactionDM]:
    result = await interactor(user_id=user_get())

    if not result:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Transactions not found"
        )

    return result