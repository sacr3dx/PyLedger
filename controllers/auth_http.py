from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter
from application.dto import UserCreateDTO
from application.interactors import CreateUserInteractor


user_router = APIRouter(prefix="/user", route_class=DishkaRoute, tags=["Auth_function"])

@user_router.post("/registration")
async def add_user(
        data: UserCreateDTO,
        interactor: FromDishka[CreateUserInteractor]
) -> str:
    return await interactor(dt=data)

