from typing import Annotated

from dishka.integrations.fastapi import inject, FromDishka
from fastapi import HTTPException
from fastapi.params import Cookie
from uuid import UUID

from application.interfaces.auth import SessionReader


@inject
async def get_current_user_id(
        sessions: FromDishka[SessionReader],
        session_id: Annotated[str | None, Cookie()] = None
) -> UUID:
    if not session_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    user_id = await sessions.get_user_id(session_id)
    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session"
        )

    return user_id