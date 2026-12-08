from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, HTTPException, Response

from application.dto import UserCreateDTO, UserLoginDTO
from application.interactors import CreateUserInteractor, LoginUserInteractor

user_router = APIRouter(prefix="/user", route_class=DishkaRoute, tags=["Auth_function"])

@user_router.post("/registration")
async def add_user(
        data: UserCreateDTO,
        interactor: FromDishka[CreateUserInteractor]
) -> str:
    return await interactor(dt=data)

@user_router.post("/login")
async def login_user(
        data: UserLoginDTO,
        interactor: FromDishka[LoginUserInteractor],
        response: Response
) -> str:
    session_id = await interactor(email=data.email, password=data.password)

    if session_id is None:
        raise HTTPException(
            status_code=401,
            detail="Email or password isn't correct"
        )

    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        samesite="lax",
        max_age=3600
    )

    return "Logged in"

