from decimal import Decimal
from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends
from uuid import UUID

from application.interactors.analytic_interactors import ReadBalanceInteractor
from controllers.auth_dependencies import get_current_user_id

analytic_router = APIRouter(prefix="/analytic", route_class=DishkaRoute, tags=["Analytic_functions"])

@analytic_router.get("/balance")
async def get_balance(
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[ReadBalanceInteractor]
) -> Decimal:
    return await interactor(
        user_id=user_id,
    )