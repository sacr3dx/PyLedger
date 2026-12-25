from typing import Annotated

from fastapi import APIRouter, Depends, Path, HTTPException
from dishka.integrations.fastapi import DishkaRoute, FromDishka
from uuid import UUID

from starlette.status import HTTP_404_NOT_FOUND, HTTP_409_CONFLICT

from application.dto import CategoryDTO
from application.interactors import CreateCategoryInteractor, DeleteCategoryInteractor, ReadCategoryInteractor, \
    AllReadCategoryInteractor, UpdateCategoryInteractor
from domain.entities import CategoryDM
from domain.exceptions import CategoryInUseError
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

@category_router.delete("/{category_id:uuid}")
async def delete_category(
        category_id: Annotated[UUID, Path(description="Category_ID", title="Category_ID")],
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[DeleteCategoryInteractor]
) -> str:
    try:
        result = await interactor(
            user_id=user_id,
            uuid=category_id
        )
    except CategoryInUseError:
        raise HTTPException(
            status_code=HTTP_409_CONFLICT,
            detail="Category contains transactions"
        )

    if result is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    return result

@category_router.get("/{category_id:uuid}")
async def get_category(
        category_id: Annotated[UUID, Path(description="Category_ID", title="Category_ID")],
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[ReadCategoryInteractor]
) -> CategoryDM:
    category_dm = await interactor(
        user_id=user_id,
        uuid=category_id
    )

    if category_dm is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    return category_dm

@category_router.get("/all_categories")
async def get_all_categories(
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[AllReadCategoryInteractor],
) -> list[CategoryDM]:
    result = await interactor(user_id=user_id)

    if not result:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Categories not found"
        )

    return result

@category_router.patch("/{category_id:uuid}")
async def update_category(
        category_id: Annotated[UUID, Path(description="Category_ID", title="Category_ID")],
        data: CategoryDTO,
        user_id: Annotated[UUID, Depends(get_current_user_id)],
        interactor: FromDishka[UpdateCategoryInteractor]
) -> str:

    dto = CategoryDTO(
        name=data.name,
        type=data.type
    )

    result = await interactor(
        user_id=user_id,
        uuid=category_id,
        dt=dto
    )

    if result is None:
        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    return result
