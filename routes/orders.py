"""Оформление и просмотр заказов текущего пользователя."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_user
from models import Order, User
from schemas import OrderCreate, OrderView
from services import place_order

router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.post("", response_model=OrderView, status_code=201)
def create_order(data: OrderCreate, user: User = Depends(get_current_user),
                 session: Session = Depends(get_session)):
    return place_order(session, data, user)


@router.get("", response_model=list[OrderView])
def my_orders(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    return session.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.id.desc())).all()
