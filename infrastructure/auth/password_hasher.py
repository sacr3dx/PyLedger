from application.interfaces.auth import AuthPasswordHasher
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

class Argon2PasswordHasher(
    AuthPasswordHasher
):
    def __init__(self) -> None:
        self._hasher = PasswordHasher()

    def hash(
            self,
            password: str
    ) -> str:
        return self._hasher.hash(password)

    def verify(
            self,
            password: str,
            hashed_password: str
    ) -> bool:
        try:
            return self._hasher.verify(hashed_password, password)
        except VerifyMismatchError:
            return False