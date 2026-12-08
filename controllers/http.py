from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Path, HTTPException, Depends
from uuid import UUID

from starlette.status import HTTP_404_NOT_FOUND

from application.dto import TransactionDTO
from application.interactors import AddTransactionInteractor, ReadTransactionInteractor, DeleteTransactionInteractor, \
    UpdateTransactionInteractor, AllReadTransactionInteractor
from domain.entities import TransactionDM
from controllers.auth_dependencies import get_current_user_id

transaction_router = APIRouter(prefix="/transaction", route_class=DishkaRoute, tags=["Transaction_functions"])

@transaction_router.post("/add_transaction")
async def add_transaction(
        data: TransactionDTO,
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[AddTransactionInteractor]
) -> TransactionDM:

    dto = TransactionDTO(
        category_id=data.category_id,
        amount=data.amount,
        description=data.description,
        date=data.date
    )

    result = await interactor(
        user_id=user_id,
        dt=dto)
    return result

@transaction_router.get("/{transaction_id:uuid}")
async def get_transaction(
        transaction_id: Annotated[UUID, Path(description="Transaction_ID", title="Transaction_ID")],
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[ReadTransactionInteractor]
) -> TransactionDM:
    transaction_dm = await interactor(
        user_id=user_id,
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
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[DeleteTransactionInteractor]
) -> str:

    result = await interactor(
        user_id=user_id,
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
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[UpdateTransactionInteractor]
) -> str:

    dto = TransactionDTO(
        category_id=data.category_id,
        amount=data.amount,
        description=data.description,
        date=data.date
    )

    result = await interactor(
        user_id=user_id,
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
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[AllReadTransactionInteractor],
) -> list[TransactionDM]:
    result = await interactor(user_id=user_id)

    if not result:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Transactions not found"
        )

    return result