from typing import Annotated

from fastapi import APIRouter, Depends
from dishka.integrations.fastapi import DishkaRoute, FromDishka
from uuid import UUID
from application.dto import CategoryDTO
from application.interactors import CreateCategoryInteractor
from domain.entities import CategoryDM
from controllers.auth_dependencies import get_current_user_id

category_router = APIRouter(prefix="/category", route_class=DishkaRoute, tags=["Category_functions"])

@category_router.post("/add_category")
async def add_category(
        data: CategoryDTO,
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[CreateCategoryInteractor]
) -> CategoryDM:

    dto = CategoryDTO(
        name=data.name,
        type=data.type
    )

    result = await interactor(
        user_id=user_id,
        dt=dto)
    return result
