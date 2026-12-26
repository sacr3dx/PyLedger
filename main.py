from contextlib import asynccontextmanager

from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncEngine

from config import Config
from controllers.analytic_http import analytic_router
from infrastructure.database.database import check_engine, check_migrations
from ioc import AppProvide
from controllers.http import transaction_router
from controllers.auth_http import user_router
from controllers.category_http import category_router

config = Config()
container = make_async_container(AppProvide(), context={Config: config})


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        engine = await container.get(AsyncEngine)

        await check_engine(engine)
        await check_migrations(engine)

        yield
    finally:
        await container.close()

def get_app() -> FastAPI:
    _app = FastAPI(title="PyLedger", lifespan=lifespan)
    _app.include_router(transaction_router)
    _app.include_router(user_router)
    _app.include_router(category_router)
    _app.include_router(analytic_router)
    setup_dishka(container, _app)
    return _app

app = get_app()

# docker compose up -d --build app