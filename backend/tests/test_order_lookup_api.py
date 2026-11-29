"""GET /api/orders/lookup: an order is only returned for the matching id and checkout phone."""
import pytest
from fastapi.testclient import TestClient

from app.db.session import get_conn
from app.main import app

CHECKOUT = {
    "customer_name": "Nguyễn Văn A", "phone": "0901 234 567", "address": "12 Lê Lợi, Quận 1, TP.HCM",
    "items": [{"product_id": 1, "quantity": 2}],
}


@pytest.fixture
def client(conn):
    def override():
        yield conn

    app.dependency_overrides[get_conn] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def order_id(client):
    return client.post("/api/orders", json=CHECKOUT).json()["order_id"]


def lookup(client, order_id, phone):
    return client.get("/api/orders/lookup", params={"order_id": order_id, "phone": phone})


def test_returns_order_with_lines_for_matching_phone(client, order_id):
    res = lookup(client, order_id, "0901234567")
    assert res.status_code == 200
    body = res.json()
    assert body["order_id"] == order_id
    assert body["customer_name"] == "Nguyễn Văn A"
    assert body["total"] == 40_000_000
    assert [(i["product_name"], i["quantity"]) for i in body["items"]] == [("Apple iPhone 15", 2)]


@pytest.mark.parametrize("phone", ["0901 234 567", "0901.234.567", "+84901234567", "84901234567"])
def test_phone_formats_match_the_same_number(client, order_id, phone):
    assert lookup(client, order_id, phone).status_code == 200


def test_wrong_phone_and_unknown_id_are_indistinguishable(client, order_id):
    wrong_phone = lookup(client, order_id, "0912345678")
    unknown_id = lookup(client, order_id + 99, "0901234567")
    assert wrong_phone.status_code == unknown_id.status_code == 404
    assert wrong_phone.json() == unknown_id.json()


def test_rejects_malformed_phone(client, order_id):
    assert lookup(client, order_id, "abc").status_code == 422
