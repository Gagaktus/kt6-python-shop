from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_user
from models import Order, Product, User
from schemas import OrderCreate, OrderView

router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.post("", response_model=OrderView, status_code=201)
def create_order(data: OrderCreate, user: User = Depends(get_current_user),
                 session: Session = Depends(get_session)):
    products = session.scalars(select(Product).where(Product.id.in_(data.product_ids))).all()
    if len(products) != len(data.product_ids):
        raise HTTPException(404, "Один из товаров не найден")
    order = Order(user_id=user.id, products=products, total_price=sum(p.price for p in products))
    session.add(order)
    session.commit()
    return order


@router.get("", response_model=list[OrderView])
def my_orders(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    return session.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.id.desc())).all()
