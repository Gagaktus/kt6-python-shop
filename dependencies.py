"""Получение пользователя по JWT и проверка роли для защищённых маршрутов."""

from fastapi import Depends, HTTPException
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from database import get_session
from models import User, UserRole
from security import SECRET_KEY, oauth2_scheme


def get_current_user(
    token: str = Depends(oauth2_scheme), session: Session = Depends(get_session)
) -> User:
    error = HTTPException(401, "Требуется вход", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"], options={"require_exp": True})
        user_id = int(payload["sub"])
    except (JWTError, ValueError, KeyError, TypeError):
        raise error
    user = session.get(User, user_id)
    if user is None:
        raise error
    return user


def require_role(*allowed_roles: UserRole):
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(403, "Недостаточно прав")
        return current_user

    return role_checker
