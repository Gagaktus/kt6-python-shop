"""Точка входа FastAPI для учебного магазина."""

import os

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from dependencies import get_current_user, require_role
from limiter import limiter
from models import User, UserRole
from routes import admin, auth, orders, products, tasks
from schemas import UserProfile

app = FastAPI(title="Учебный магазин", description="Каталог товаров и личные заказы", version="1.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
origins = os.getenv("CORS_ORIGINS", "https://newlxp.ru,http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in origins.split(",") if origin.strip() and origin.strip() != "*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)
for module in (auth, products, orders, admin, tasks):
    app.include_router(module.router)


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/docs")


@app.get("/health", tags=["Сервис"])
def health():
    return {"status": "ok"}


@app.get("/profile", response_model=UserProfile, tags=["Профиль"])
def profile(user: User = Depends(get_current_user)):
    return user


@app.get("/moderate", tags=["Администрирование"])
def moderate_page(user: User = Depends(require_role(UserRole.ADMIN, UserRole.MODERATOR))):
    return {"message": "Страница модератора", "user_email": user.email}
