import pytest
from app.schemas.models import UserCreate, ProductCreate

@pytest.mark.asyncio
async def test_register_and_login(client):
    res = await client.post("/api/auth/register", json={"email": "test@example.com", "password": "secret123"})
    assert res.status_code == 201
    res = await client.post("/api/auth/login", json={"email": "test@example.com", "password": "secret123"})
    assert res.status_code == 200 and "access_token" in res.json()

@pytest.mark.asyncio
async def test_crud_products(client):
    # Auth
    await client.post("/api/auth/register", json={"email": "admin@test.com", "password": "pass1234"})
    login = await client.post("/api/auth/login", json={"email": "admin@test.com", "password": "pass1234"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create
    res = await client.post("/api/products/", json={"name": "Laptop", "price": 999.99, "stock": 10}, headers=headers)
    assert res.status_code == 201
    pid = res.json()["id"]

    # Read
    res = await client.get("/api/products/", headers=headers)
    assert res.status_code == 200 and res.json()["total"] >= 1