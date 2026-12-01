"""Статистика магазина и изменение ролей администратором."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database import get_session
from dependencies import require_role
from models import Order, User, UserRole
from schemas import AdminStats, UserProfile, UserRoleUpdate

router = APIRouter(prefix="/admin", tags=["Администрирование"])
admin_only = require_role(UserRole.ADMIN)


@router.get("/stats", response_model=AdminStats)
def get_stats(admin: User = Depends(admin_only), session: Session = Depends(get_session)):
    return {
        "admin_email": admin.email,
        "users": session.scalar(select(func.count(User.id))),
        "orders": session.scalar(select(func.count(Order.id))),
    }


@router.patch("/users/{user_id}/role", response_model=UserProfile)
def change_user_role(user_id: int, data: UserRoleUpdate, admin: User = Depends(admin_only),
                     session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(404, "Пользователь не найден")
    user.role = data.role
    session.commit()
    return user
