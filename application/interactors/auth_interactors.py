import datetime

from application.dto import UserCreateDTO
from application.interfaces import auth, transactions
from domain.entities import UserDM


class CreateUserInteractor:
    def __init__(
            self,
            create_user: auth.UserCreator,
            generate_uuid: transactions.GenerateUUID,
            hash_password: auth.AuthPasswordHasher
    ) -> None:
        self._create_user = create_user
        self._generate_uuid = generate_uuid
        self._hash_password = hash_password

    async def __call__(
            self,
            dt: UserCreateDTO
    ) -> str:
        password = self._hash_password.hash(dt.hashed_password)

        user = UserDM(
            id=self._generate_uuid(),
            username=dt.username,
            email=dt.email,
            hashed_password=password,
            created_at=datetime.datetime.now()
        )

        return await self._create_user.create(user)


class LoginUserInteractor:
    def __init__(
            self,
            login_user: auth.UserLogin,
            user_reader: auth.UserReader,
            password_hasher: auth.AuthPasswordHasher
    ) -> None:
        self._login_user = login_user
        self._user_reader = user_reader
        self._password_hasher = password_hasher

    async def __call__(
            self,
            email: str,
            password: str
    ) -> str | None:
        user = await self._user_reader.read_by_email(email)
        if user is None:
            return None

        if not self._password_hasher.verify(password, user.hashed_password):
            return None

        return await self._login_user.login(user.id)


class LogoutUserInteractor:
    def __init__(
            self,
            logout_user: auth.UserLogout
    ) -> None:
        self._logout_user = logout_user

    async def __call__(
            self,
            session_id: str
    ) -> str:
        return await self._logout_user.logout(session_id)
