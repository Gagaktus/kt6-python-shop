"""Регистрация и получение токена через OAuth2 Password Flow."""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from celery_app import queue_welcome
from database import get_session
from limiter import limiter
from models import User
from schemas import RegistrationResult, Token, UserRegister
from security import create_token, verify_password
from services import register_user

router = APIRouter(prefix="/auth", tags=["Вход и регистрация"])


@router.post("/register", response_model=RegistrationResult, status_code=201)
def register(data: UserRegister, session: Session = Depends(get_session)):
    user = register_user(session, data)
    return {"id": user.id, "email": user.email, "task_id": queue_welcome(user.id)}


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
def login(request: Request, form_data: OAuth2PasswordRequestForm = Depends(),
          session: Session = Depends(get_session)):
    user = session.scalar(select(User).where(User.email == form_data.username))
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(401, "Неверный email или пароль", headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": create_token(user.id), "token_type": "bearer"}
