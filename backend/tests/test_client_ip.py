"""Rate limits and login history use the visitor's IP behind the Vercel proxy, and cannot be fooled by forged headers."""
import pytest
from fastapi.testclient import TestClient

from app.api.v1.auth import login_limiter
from app.db.session import get_conn
from app.main import app

SECRET = "test-secret"


@pytest.fixture
def client(conn, monkeypatch):
    def override():
        yield conn

    monkeypatch.setenv("ORIGIN_SECRET", SECRET)
    app.dependency_overrides[get_conn] = override
    login_limiter._hits.clear()
    yield TestClient(app)
    login_limiter._hits.clear()
    app.dependency_overrides.clear()


def attempt(client, visitor, secret=SECRET):
    headers = {"x-forwarded-for": f"{visitor}, 76.76.21.21, 76.76.21.21"}
    if secret is not None:
        headers["x-origin-secret"] = secret
    body = {"email": "a@example.com", "password": "wrong password"}
    return client.post("/api/auth/login", json=body, headers=headers).status_code


def logged_ips(conn):
    return {row[0] for row in conn.execute("SELECT ip FROM login_events")}


def test_each_visitor_behind_vercel_has_their_own_limit(client, conn):
    assert [attempt(client, "203.0.113.1") for _ in range(11)] == [401] * 10 + [429]
    assert attempt(client, "203.0.113.2") == 401
    assert logged_ips(conn) == {"203.0.113.1", "203.0.113.2"}


@pytest.mark.parametrize("secret", [None, "", "wrong", "sai-mật-khẩu".encode()])
def test_forged_ip_without_the_secret_is_ignored(client, conn, secret):
    statuses = [attempt(client, f"203.0.113.{n}", secret) for n in range(11)]
    assert statuses == [401] * 10 + [429]
    assert logged_ips(conn) == {"testclient"}


def test_forwarded_ip_is_ignored_when_no_secret_is_configured(client, conn, monkeypatch):
    monkeypatch.setenv("ORIGIN_SECRET", "")
    attempt(client, "203.0.113.1", "")
    assert logged_ips(conn) == {"testclient"}


def test_invalid_forwarded_ip_falls_back_to_the_connection(client, conn):
    assert attempt(client, "not-an-ip") == 401
    assert logged_ips(conn) == {"testclient"}
