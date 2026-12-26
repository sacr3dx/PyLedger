from redis.asyncio import Redis
from collections.abc import AsyncIterable
from uuid import uuid4

from dishka import AnyOf, Provider, Scope, provide, from_context
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from application.interactors import (
    AddTransactionInteractor,
    ReadTransactionInteractor,
    DeleteTransactionInteractor,
    UpdateTransactionInteractor,
    AllReadTransactionInteractor,
    CreateUserInteractor, LoginUserInteractor, LogoutUserInteractor, CreateCategoryInteractor, DeleteCategoryInteractor,
    ReadCategoryInteractor, AllReadCategoryInteractor, UpdateCategoryInteractor
)
from application.interactors.analytic_interactors import ReadBalanceInteractor
from application.interfaces import transactions, auth, categories, analytics
from config import Config
from infrastructure.gateways.analytic_gateways import AnalyticGateway
from infrastructure.redis.redis_client import new_redis_client
from infrastructure.auth.password_hasher import Argon2PasswordHasher
from infrastructure.database.database import new_session_maker
from infrastructure.gateways.auth_gateways import AuthGateway
from infrastructure.gateways.category_gateways import CategoryGateway
from infrastructure.gateways.transaction_gateways import TransactionGateway
from infrastructure.gateways.session_gateways import RedisGateway


class AppProvide(Provider):

    @provide(scope=Scope.APP)
    def get_uuid_generator(self) -> transactions.GenerateUUID:
        return uuid4
    
    @provide(scope=Scope.APP)
    async def get_engine(self, config: Config) -> AsyncIterable[AsyncEngine]:
        engine, _ = new_session_maker(config.postgres)

        yield engine
        
        await engine.dispose()


    @provide(scope=Scope.APP)
    def get_session_maker(
        self,
        engine: AsyncEngine,
    ) -> async_sessionmaker[AsyncSession]:
       
        return async_sessionmaker(
            engine,
            class_=AsyncSession,
            autoflush=False,
            expire_on_commit=False,
        )

    @provide(scope=Scope.REQUEST)  
    async def get_session(self, session_maker: async_sessionmaker[AsyncSession]) -> AsyncIterable[AsyncSession]:
        async with session_maker() as session:  
            yield session

    @provide(scope=Scope.APP)
    async def get_redis(self, config: Config) -> AsyncIterable[Redis]:
        async with new_redis_client(config.redis) as client:
            yield client

    transaction_gateways = provide(
        TransactionGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[
            transactions.TransactionCreator,
            transactions.TransactionReader,
            transactions.AllTransactionReader,
            transactions.TransactionUpdater,
            transactions.TransactionDeleter,
        ]
    )

    auth_gateways = provide(
        AuthGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[auth.UserCreator, auth.UserReader],
    )

    category_gateways = provide(
        CategoryGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[
            categories.CategoryCreator,
            categories.CategoryDeleter,
            categories.CategoryReader,
            categories.AllCategoryReader,
            categories.CategoryUpdater
        ])

    analytic_gateways = provide(
        AnalyticGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[
            analytics.BalanceReader
        ]
    )

    password_hasher = provide(
        Argon2PasswordHasher,
        provides=auth.AuthPasswordHasher,
        scope=Scope.APP,
    )

    redis_gateway = provide(
        RedisGateway,
        provides=AnyOf[
            auth.UserLogin,
            auth.SessionReader,
            auth.UserLogout
        ],
        scope=Scope.APP,
    )

    # Interactors for operation with transactions
    add_transaction_interactor = provide(AddTransactionInteractor, scope=Scope.REQUEST)
    read_transaction_interactor = provide(ReadTransactionInteractor, scope=Scope.REQUEST)
    delete_transaction_interactor = provide(DeleteTransactionInteractor, scope=Scope.REQUEST)
    update_transaction_interactor = provide(UpdateTransactionInteractor, scope=Scope.REQUEST)
    all_read_transaction_interactor = provide(AllReadTransactionInteractor, scope=Scope.REQUEST)

    # Interactors for operation with users
    add_user_interactor = provide(CreateUserInteractor, scope=Scope.REQUEST)
    login_user_interactor = provide(LoginUserInteractor, scope=Scope.REQUEST)
    logout_user_interactor = provide(LogoutUserInteractor, scope=Scope.REQUEST)

    # Interactors for operation with categories
    add_category_interactor = provide(CreateCategoryInteractor, scope=Scope.REQUEST)
    delete_category_interactor = provide(DeleteCategoryInteractor, scope=Scope.REQUEST)
    read_category_interactor = provide(ReadCategoryInteractor, scope=Scope.REQUEST)
    all_read_category_interactor = provide(AllReadCategoryInteractor, scope=Scope.REQUEST)
    update_category_interactor = provide(UpdateCategoryInteractor, scope=Scope.REQUEST)

    #Interactors for analytics
    read_balance_interactor = provide(ReadBalanceInteractor, scope=Scope.REQUEST)

    config = from_context(provides=Config, scope=Scope.APP)