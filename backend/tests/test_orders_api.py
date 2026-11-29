"""POST /api/orders against the fixture catalog.

Fixture ids: 1 iPhone 15 (stock 100, 20.000.000), 2 iPhone 15 Pro (stock 5, 28.000.000), 3 iPhone 12 (stock 0).
"""
import pytest
from fastapi.testclient import TestClient

from app.db.session import get_conn
from app.main import app

CUSTOMER = {"customer_name": "Nguyễn Văn A", "phone": "0901 234 567", "address": "12 Lê Lợi, Quận 1, TP.HCM"}


@pytest.fixture
def client(conn):
    """Shares the `conn` fixture so tests can inspect stock and orders after each call."""

    def override():
        yield conn

    app.dependency_overrides[get_conn] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def order(*items, **overrides):
    return {**CUSTOMER, "items": [{"product_id": pid, "quantity": qty} for pid, qty in items], **overrides}


def stock_of(conn, product_id):
    return conn.execute("SELECT stock FROM products WHERE id = ?", (product_id,)).fetchone()["stock"]


def order_count(conn):
    return conn.execute("SELECT count(*) FROM orders").fetchone()[0]


def test_places_order_prices_from_catalog_and_reduces_stock(client, conn):
    res = client.post("/api/orders", json=order((1, 2), (2, 1)))
    assert res.status_code == 201
    body = res.json()
    assert body["total"] == 2 * 20_000_000 + 28_000_000
    assert body["item_count"] == 3
    assert stock_of(conn, 1) == 98
    assert stock_of(conn, 2) == 4

    saved = conn.execute("SELECT * FROM orders WHERE id = ?", (body["order_id"],)).fetchone()
    assert saved["phone"] == "0901234567"  # separators stripped
    items = conn.execute("SELECT product_name, unit_price, quantity FROM order_items ORDER BY product_id").fetchall()
    assert [tuple(i) for i in items] == [("Apple iPhone 15", 20_000_000, 2), ("Apple iPhone 15 Pro", 28_000_000, 1)]


def test_same_product_listed_twice_is_merged(client, conn):
    res = client.post("/api/orders", json=order((1, 2), (1, 3)))
    assert res.status_code == 201
    assert res.json()["item_count"] == 5
    assert stock_of(conn, 1) == 95
    assert conn.execute("SELECT count(*) FROM order_items").fetchone()[0] == 1


def test_not_enough_stock_is_409_and_changes_nothing(client, conn):
    res = client.post("/api/orders", json=order((2, 6)))
    assert res.status_code == 409
    assert "iPhone 15 Pro" in res.json()["detail"]
    assert stock_of(conn, 2) == 5
    assert order_count(conn) == 0


def test_sold_out_product_is_409(client, conn):
    assert client.post("/api/orders", json=order((3, 1))).status_code == 409
    assert order_count(conn) == 0


def test_failure_on_a_later_line_rolls_back_earlier_lines(client, conn):
    res = client.post("/api/orders", json=order((1, 1), (2, 6)))
    assert res.status_code == 409
    assert stock_of(conn, 1) == 100  # line 1 was already decremented inside the transaction
    assert order_count(conn) == 0


def test_unknown_product_is_422_and_changes_nothing(client, conn):
    res = client.post("/api/orders", json=order((1, 1), (999, 1)))
    assert res.status_code == 422
    assert stock_of(conn, 1) == 100
    assert order_count(conn) == 0


@pytest.mark.parametrize(
    "payload",
    [
        order((1, 1), phone="12345"),
        order((1, 1), phone="abc"),
        order((1, 1), customer_name="   "),
        order((1, 1), address="abc"),
        order((1, 0)),
        order((1, 1001)),
        {**CUSTOMER, "items": []},
        {**CUSTOMER},
        {**order((1, 1)), "total": 1},
        {**CUSTOMER, "items": [{"product_id": 1, "quantity": 1, "unit_price": 1}]},
    ],
    ids=["short-phone", "letters-phone", "blank-name", "short-address", "zero-qty", "huge-qty",
         "no-items", "missing-items", "client-total", "client-price"],
)
def test_invalid_payload_is_422(client, conn, payload):
    assert client.post("/api/orders", json=payload).status_code == 422
    assert order_count(conn) == 0


@pytest.mark.parametrize("phone", ["0901234567", "0901.234.567", "+84901234567", "84901234567"])
def test_accepts_vietnamese_phone_formats(client, phone):
    assert client.post("/api/orders", json=order((1, 1), phone=phone)).status_code == 201


def test_orders_survive_reseeding_the_catalog(client, conn):
    from app.db.seed import seed_products

    assert client.post("/api/orders", json=order((1, 1))).status_code == 201
    seed_products(conn)  # deletes and re-inserts every product
    assert order_count(conn) == 1
