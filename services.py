"""Регистрация, добавление товаров и оформление заказов"""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import Order, Product, User
from schemas import OrderCreate, ProductCreate, UserRegister
from security import hash_password


def register_user(session: Session, data: UserRegister) -> User:
    user = User(
        name=data.name or data.email.split("@")[0],
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        if session.scalar(select(User.id).where(User.email == data.email)) is None:
            raise
        raise HTTPException(409, "Email уже занят")
    return user


def add_product(session: Session, data: ProductCreate, seller: User) -> Product:
    product = Product(**data.model_dump(), created_by_id=seller.id)
    session.add(product)
    session.commit()
    return product


def place_order(session: Session, data: OrderCreate, buyer: User) -> Order:
    products = session.scalars(select(Product).where(Product.id.in_(data.product_ids))).all()
    if len(products) != len(data.product_ids):
        raise HTTPException(404, "Один из товаров не найден")
    order = Order(
        user_id=buyer.id,
        products=products,
        total_price=sum(product.price for product in products),
    )
    session.add(order)
    session.commit()
    return order
