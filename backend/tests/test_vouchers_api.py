"""Voucher preview (POST /api/vouchers/check) and voucher use at checkout.

Fixture ids: 1 iPhone 15 (20.000.000), 2 iPhone 15 Pro (28.000.000). Default vouchers come from open_database.
"""
import pytest
from fastapi.testclient import TestClient

from app.db.seed_vouchers import ensure_default_vouchers
from app.db.session import get_conn
from app.main import app

CUSTOMER = {"customer_name": "Nguyễn Văn A", "phone": "0901234567", "address": "12 Lê Lợi, Quận 1, TP.HCM"}


@pytest.fixture
def client(conn):
    ensure_default_vouchers(conn)

    def override():
        yield conn

    app.dependency_overrides[get_conn] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def check(client, code, qty=1):
    return client.post("/api/vouchers/check", json={"code": code, "items": [{"product_id": 1, "quantity": qty}]})


def test_percent_voucher_is_capped(client):
    body = check(client, "giam10").json()  # code is case-insensitive; 10% of 20M = 2M, capped at 500k
    assert (body["code"], body["discount"], body["total"]) == ("GIAM10", 500_000, 19_500_000)


def test_fixed_voucher(client):
    assert check(client, "GIAM50K").json()["discount"] == 50_000


def test_unknown_voucher_rejected(client):
    res = check(client, "NOPE")
    assert res.status_code == 422 and "không tồn tại" in res.json()["detail"]


def test_min_order_enforced(client, conn):
    conn.execute("UPDATE vouchers SET min_order = 30000000 WHERE code = 'GIAM50K'")
    assert check(client, "GIAM50K").status_code == 422
    assert check(client, "GIAM50K", qty=2).status_code == 200


def test_expired_voucher_rejected(client, conn):
    conn.execute("UPDATE vouchers SET expires_at = '2000-01-01T00:00:00' WHERE code = 'GIAM10'")
    assert "hết hạn" in check(client, "GIAM10").json()["detail"]


def test_order_applies_discount_and_consumes_use(client, conn):
    res = client.post(
        "/api/orders", json={**CUSTOMER, "items": [{"product_id": 1, "quantity": 1}], "voucher_code": "GIAM50K"}
    )
    assert res.status_code == 201
    assert (res.json()["discount"], res.json()["total"]) == (50_000, 19_950_000)
    saved = conn.execute("SELECT total, discount, voucher_code FROM orders").fetchone()
    assert tuple(saved) == (19_950_000, 50_000, "GIAM50K")
    assert conn.execute("SELECT used_count FROM vouchers WHERE code = 'GIAM50K'").fetchone()[0] == 1


def test_exhausted_voucher_blocks_order_and_keeps_stock(client, conn):
    conn.execute("UPDATE vouchers SET usage_limit = 1, used_count = 1 WHERE code = 'GIAM10'")
    res = client.post(
        "/api/orders", json={**CUSTOMER, "items": [{"product_id": 1, "quantity": 1}], "voucher_code": "GIAM10"}
    )
    assert res.status_code == 422
    assert conn.execute("SELECT count(*) FROM orders").fetchone()[0] == 0
    assert conn.execute("SELECT stock FROM products WHERE id = 1").fetchone()[0] == 100
