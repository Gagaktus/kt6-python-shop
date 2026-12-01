"""Проверки регистрации, доступа по ролям и покупок через HTTP API."""

from uuid import uuid4

from sqlalchemy import select

from database import SessionLocal
from models import User
from security import verify_password


def account(client):
    email = f"student-{uuid4().hex}@example.com"
    password = "student-password"
    credentials = {"email": email, "password": password}
    result = client.post("/auth/register", json=credentials)
    assert result.status_code == 201, result.text
    token = client.post("/auth/login", data={"username": email, "password": password})
    assert token.status_code == 200
    headers = {"Authorization": "Bearer " + token.json()["access_token"]}
    return credentials, result.json(), headers


def test_registration_and_welcome(client):
    credentials, registered, headers = account(client)
    assert client.post("/auth/register", json=credentials).status_code == 409
    profile = client.get("/profile", headers=headers).json()
    assert profile["role"] == "user"
    assert profile["welcome_message"] == "Добро пожаловать в магазин!"
    assert "hashed_password" not in profile
    status = client.get("/tasks/" + registered["task_id"], headers=headers)
    assert status.json()["status"] == "SUCCESS"
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == credentials["email"]))
        assert user.hashed_password != credentials["password"]
        assert verify_password(credentials["password"], user.hashed_password)


def test_purchase_and_roles(client):
    _, seller, seller_headers = account(client)
    _, buyer, buyer_headers = account(client)
    with SessionLocal() as session:
        session.get(User, seller["id"]).role = "admin"
        session.commit()

    product = {"name": "Тетрадь", "price": "39.90"}
    assert client.post("/products", json=product, headers=buyer_headers).status_code == 403
    assert client.get("/admin/stats", headers=buyer_headers).status_code == 403
    assert client.get("/admin/stats", headers=seller_headers).status_code == 200
    created = client.post("/products", json=product, headers=seller_headers)
    assert created.status_code == 201
    product_id = created.json()["id"]
    assert any(item["id"] == product_id for item in client.get("/products").json())

    order = client.post("/orders", json={"product_ids": [product_id]}, headers=buyer_headers)
    assert order.status_code == 201
    assert order.json()["total_price"] == "39.90"
    assert client.get("/orders", headers=buyer_headers).json()[0]["id"] == order.json()["id"]
    assert client.get("/orders", headers=seller_headers).json() == []
    for ids, status in [([], 422), ([product_id, product_id], 422), ([-1], 404)]:
        assert client.post("/orders", json={"product_ids": ids}, headers=buyer_headers).status_code == status
    changed = client.patch(f"/admin/users/{buyer['id']}/role", json={"role": "moderator"}, headers=seller_headers)
    assert changed.json()["role"] == "moderator"
    assert client.get("/moderate", headers=buyer_headers).status_code == 200


def test_login_limit(client):
    login = {"username": "missing@example.com", "password": "example-password"}
    for _ in range(5):
        assert client.post("/auth/login", data=login).status_code == 401
    assert client.post("/auth/login", data=login).status_code == 429


def test_invalid_input_and_authorization(client):
    assert client.get("/orders").status_code == 401
    assert client.get("/profile", headers={"Authorization": "Bearer invalid"}).status_code == 401
    assert client.post("/auth/register", json={"email": "abc", "password": "123"}).status_code == 422
    assert client.get("/health").json() == {"status": "ok"}
    schema = client.get("/openapi.json").json()
    assert "/orders" in schema["paths"]
    origin = "http://localhost:5173"
    assert client.get("/products", headers={"Origin": origin}).headers["access-control-allow-origin"] == origin
    assert "access-control-allow-origin" not in client.get("/products", headers={"Origin": "https://unknown.example"}).headers
