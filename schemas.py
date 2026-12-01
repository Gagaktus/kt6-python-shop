"""Схемы запросов и ответов API магазина."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from models import UserRole


class UserRegister(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=6, max_length=72)

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, password: str) -> str:
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Пароль должен занимать до 72 байт в UTF-8")
        return password


class RegistrationResult(BaseModel):
    id: int
    email: EmailStr
    task_id: str | None


class Token(BaseModel):
    access_token: str
    token_type: str


class UserRoleUpdate(BaseModel):
    role: UserRole


class UserProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: UserRole
    welcome_message: str | None


class AdminStats(BaseModel):
    admin_email: EmailStr
    users: int
    orders: int


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    description: str | None = Field(default=None, max_length=150)


class ProductView(ProductCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class OrderCreate(BaseModel):
    product_ids: list[int] = Field(min_length=1, max_length=100)

    @field_validator("product_ids")
    @classmethod
    def check_unique_products(cls, ids: list[int]) -> list[int]:
        if len(ids) != len(set(ids)):
            raise ValueError("Каждый товар можно указать один раз")
        return ids


class OrderView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    total_price: Decimal
    products: list[ProductView]


class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: str | None
