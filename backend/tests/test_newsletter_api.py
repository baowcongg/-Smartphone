"""Footer newsletter sign-up (POST /api/newsletter)."""
import pytest
from fastapi.testclient import TestClient

from app.api.v1 import newsletter
from app.db.session import get_conn
from app.main import app
from app.services.chat_rate_limiter import RateLimiter


@pytest.fixture
def client(conn, monkeypatch):
    monkeypatch.setattr(newsletter, "newsletter_limiter", RateLimiter(max_requests=5, window_seconds=60))

    def override():
        yield conn

    app.dependency_overrides[get_conn] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def subscribe(client, email):
    return client.post("/api/newsletter", json={"email": email})


def test_saves_normalized_email_and_returns_a_working_voucher(client, conn):
    res = subscribe(client, "  Khach@Example.com ")
    assert res.status_code == 201
    assert [r["email"] for r in conn.execute("SELECT email FROM newsletter_subscribers")] == ["khach@example.com"]
    check = client.post(
        "/api/vouchers/check",
        json={"code": res.json()["voucher_code"], "items": [{"product_id": 6, "quantity": 1}]},
    )
    assert check.json()["discount"] == 300_000  # the promised 10% of 3.000.000


def test_subscribing_twice_gives_the_same_answer_and_one_row(client, conn):
    first, second = subscribe(client, "a@b.vn"), subscribe(client, "A@b.vn")
    assert (first.status_code, first.json()) == (second.status_code, second.json())
    assert conn.execute("SELECT count(*) FROM newsletter_subscribers").fetchone()[0] == 1


@pytest.mark.parametrize("email", ["", "abc", "a@b", "a b@c.vn"])
def test_invalid_email_rejected(client, conn, email):
    assert subscribe(client, email).status_code == 422
    assert conn.execute("SELECT count(*) FROM newsletter_subscribers").fetchone()[0] == 0


def test_rate_limited(client):
    assert [subscribe(client, f"u{i}@b.vn").status_code for i in range(6)] == [201] * 5 + [429]
