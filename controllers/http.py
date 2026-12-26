from datetime import date
from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Path, HTTPException, Depends, Query
from uuid import UUID

from starlette.status import HTTP_404_NOT_FOUND

from application.dto import TransactionDTO, TransactionFiltersDTO, TransactionPageDTO
from application.interactors import AddTransactionInteractor, ReadTransactionInteractor, DeleteTransactionInteractor, \
    UpdateTransactionInteractor, AllReadTransactionInteractor
from domain.entities import TransactionDM
from controllers.auth_dependencies import get_current_user_id
from domain.exceptions import CategoryNotFoundError, InvalidDateRangeError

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

    try:
        result = await interactor(
            user_id=user_id,
            uuid=transaction_id,
            dt=dto
        )
    except CategoryNotFoundError:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Category not found",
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
        date_from: date | None = None,
        date_to: date | None = None,
        category_ids: Annotated[list[UUID] | None, Query()] = None,
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
        offset:Annotated[int, Query(ge=0)] = 0
) -> TransactionPageDTO:
    filters = TransactionFiltersDTO(
        date_from=date_from,
        date_to=date_to,
        category_ids=category_ids,
        limit=limit,
        offset=offset
    )
    try:
        result = await interactor(user_id=user_id, filters=filters)
    except InvalidDateRangeError:
        raise HTTPException(
            status_code=422,
            detail="Start date cannot be later than end date"
        )

    return result
