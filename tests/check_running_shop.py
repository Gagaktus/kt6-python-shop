"""Проверка регистрации и работы отдельного Celery-воркера в запущенном магазине."""

import time
from uuid import uuid4

import httpx


def check_shop(base_url):
    email = f"check-{uuid4().hex}@example.com"
    password = uuid4().hex
    with httpx.Client(base_url=base_url, timeout=10) as client:
        response = client.post("/auth/register", json={"email": email, "password": password})
        response.raise_for_status()
        task_id = response.json()["task_id"]
        assert task_id, "Регистрация не отправила задачу в Redis"

        login = client.post("/auth/login", data={"username": email, "password": password})
        login.raise_for_status()
        client.headers["Authorization"] = "Bearer " + login.json()["access_token"]
        for _ in range(30):
            task = client.get(f"/tasks/{task_id}")
            task.raise_for_status()
            status = task.json()["status"]
            assert status != "FAILURE", "Ошибка выполнения фоновой задачи"
            if status == "SUCCESS":
                break
            time.sleep(1)
        else:
            raise AssertionError("Воркер не выполнил задачу за 30 секунд")

        profile = client.get("/profile")
        profile.raise_for_status()
        assert profile.json()["welcome_message"] == "Добро пожаловать в магазин!"


if __name__ == "__main__":
    check_shop("http://127.0.0.1:8000")
