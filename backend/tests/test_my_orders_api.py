"""GET /api/orders/mine: order history of the signed-in account."""
import pytest
from fastapi.testclient import TestClient

from app.api.v1.auth import login_limiter, register_limiter
from app.db.session import get_conn
from app.main import app

CUSTOMER = {"customer_name": "Nguyễn Văn A", "phone": "0901234567", "address": "12 Lê Lợi, Quận 1, TP.HCM"}


@pytest.fixture
def client(conn):
    def override():
        yield conn

    app.dependency_overrides[get_conn] = override
    login_limiter._hits.clear()
    register_limiter._hits.clear()
    yield TestClient(app)
    app.dependency_overrides.clear()


def register(client, email="a@example.com"):
    res = client.post("/api/auth/register", json={"name": "A", "email": email, "password": "matkhau-12345"})
    assert res.status_code == 201, res.text


def place(client, product_id=1, qty=1, **extra):
    res = client.post("/api/orders", json={**CUSTOMER, "items": [{"product_id": product_id, "quantity": qty}], **extra})
    assert res.status_code == 201, res.text
    return res.json()["order_id"]


def test_requires_login(client):
    assert client.get("/api/orders/mine").status_code == 401


def test_lists_only_own_orders_newest_first_with_voucher(client):
    register(client)
    first = place(client)
    second = place(client, voucher_code="GIAM50K")
    guest = TestClient(app)
    guest_order = place(guest)  # anonymous order must not show up

    orders = client.get("/api/orders/mine").json()
    assert [o["order_id"] for o in orders] == [second, first]
    assert guest_order not in [o["order_id"] for o in orders]
    assert (orders[0]["voucher_code"], orders[0]["discount"]) == ("GIAM50K", 50_000)
    assert orders[0]["items"][0]["quantity"] == 1
    assert orders[0]["items"][0]["product_id"] == 1


def test_other_account_does_not_see_orders(client):
    register(client, "a@example.com")
    place(client)
    other = TestClient(app)
    register(other, "b@example.com")
    assert other.get("/api/orders/mine").json() == []
