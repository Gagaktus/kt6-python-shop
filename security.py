"""Хеширование паролей и выпуск токенов доступа"""

import os
from datetime import datetime, timedelta, timezone

import bcrypt
from dotenv import load_dotenv
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

load_dotenv()
SECRET_KEY = os.environ["SECRET_KEY"]
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed_password: str) -> bool:
    password_bytes = password.encode()
    return len(password_bytes) <= 72 and bcrypt.checkpw(password_bytes, hashed_password.encode())


def create_token(user_id: int, expires_delta: timedelta = timedelta(minutes=30)) -> str:
    payload = {"sub": str(user_id), "exp": datetime.now(timezone.utc) + expires_delta}
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")
