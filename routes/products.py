"""Публичный каталог и добавление товаров сотрудниками магазина."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_session
from dependencies import require_role
from models import Product, User, UserRole
from schemas import ProductCreate, ProductView
from services import add_product

router = APIRouter(prefix="/products", tags=["Каталог"])


@router.get("", response_model=list[ProductView])
def list_products(session: Session = Depends(get_session)):
    return session.scalars(select(Product).order_by(Product.id)).all()


@router.post("", response_model=ProductView, status_code=201)
def create_product(
    data: ProductCreate,
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MODERATOR)),
    session: Session = Depends(get_session),
):
    return add_product(session, data, user)
