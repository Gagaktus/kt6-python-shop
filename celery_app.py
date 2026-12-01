"""Постановка в очередь и сохранение приветствия после регистрации."""

import os

from celery import Celery
from kombu.exceptions import OperationalError

from database import SessionLocal
from models import User

broker_url = os.getenv("CELERY_BROKER") or os.getenv("REDIS_URL", "redis://localhost:6379/0")
celery_app = Celery("shop", broker=broker_url, backend=broker_url)


@celery_app.task
def save_welcome_message(user_id: int):
    with SessionLocal() as session:
        user = session.get(User, user_id)
        if user:
            user.welcome_message = "Добро пожаловать в магазин!"
            session.commit()
    return "Готово"


def queue_welcome(user_id: int) -> str | None:
    try:
        return save_welcome_message.apply_async(args=[user_id], retry=False).id
    except OperationalError:
        # Регистрация уже сохранена. Пользователь может повторить отправку из профиля.
        return None
