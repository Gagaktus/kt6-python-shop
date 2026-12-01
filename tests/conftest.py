"""Тестовая база, миграции и HTTP-клиент для проверок API."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

# В CI используется отдельная PostgreSQL, локально создаётся временная SQLite.
test_dir = TemporaryDirectory()
test_file = Path(test_dir.name, "shop.db").as_posix()
os.environ["DATABASE_URL"] = os.getenv("TEST_DATABASE_URL", f"sqlite:///{test_file}")
os.environ["SECRET_KEY"] = "test-only-secret-key-for-pytest-runs"
os.environ["CELERY_BROKER"] = "memory://"

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from celery_app import celery_app
from database import engine
from limiter import limiter
from main import app


@pytest.fixture(scope="session", autouse=True)
def database():
    command.upgrade(Config("alembic.ini"), "head")
    celery_app.conf.update(
        result_backend="cache+memory://", task_always_eager=True, task_store_eager_result=True
    )
    yield
    engine.dispose()
    test_dir.cleanup()


@pytest.fixture
def client():
    limiter.reset()
    with TestClient(app) as test_client:
        yield test_client
