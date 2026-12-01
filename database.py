"""Подключение к базе магазина и сессия SQLAlchemy для каждого запроса."""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()
database_url = os.getenv("DATABASE_URL", "postgresql://postgres:123@localhost:5433/appdb")
for prefix in ("postgres://", "postgresql://"):
    if database_url.startswith(prefix):
        database_url = database_url.replace(prefix, "postgresql+psycopg://", 1)
        break

engine = create_engine(database_url, pool_pre_ping=True)


class Base(DeclarativeBase):
    pass


SessionLocal = sessionmaker(bind=engine)


def get_session():
    with SessionLocal() as session:
        yield session
