"""Login history, signed-in accounts and the admin password gate."""
import base64

import pytest
from fastapi.testclient import TestClient

from app.api.v1.auth import login_limiter, register_limiter
from app.db.session import get_conn
from app.main import app

PASSWORD = "matkhau-12345"


@pytest.fixture
def client(conn, monkeypatch):
    monkeypatch.setenv("LEADS_ADMIN_PASSWORD", "admin-secret")

    def override():
        yield conn

    app.dependency_overrides[get_conn] = override
    login_limiter._hits.clear()
    register_limiter._hits.clear()
    yield TestClient(app)
    app.dependency_overrides.clear()


def basic(password):
    return {"Authorization": "Basic " + base64.b64encode(f"admin:{password}".encode()).decode()}


def fetch(client, password="admin-secret"):
    return client.get("/api/admin/logins", headers=basic(password))


def test_events_and_active_sessions_are_recorded(client):
    client.post("/api/auth/register", json={"name": "A", "email": "a@example.com", "password": PASSWORD},
                headers={"user-agent": "TestBrowser/1.0"})
    client.post("/api/auth/login", json={"email": "a@example.com", "password": "sai-mat-khau-1"})
    client.post("/api/auth/login", json={"email": "ghost@example.com", "password": PASSWORD})
    client.post("/api/auth/login", json={"email": "a@example.com", "password": PASSWORD})

    body = fetch(client).json()
    assert [e["kind"] for e in body["recent_events"]] == ["login", "login_failed", "login_failed", "register"]
    assert body["recent_events"][3]["user_agent"] == "TestBrowser/1.0"
    assert body["recent_events"][1]["user_id"] is None  # unknown email
    assert body["active_users"] == 1 and len(body["active_sessions"]) == 2  # register + login sessions
    assert "password" not in str(body).lower()


def test_logout_is_recorded_and_ends_the_session(client):
    client.post("/api/auth/register", json={"name": "A", "email": "a@example.com", "password": PASSWORD})
    client.post("/api/auth/logout")
    body = fetch(client).json()
    assert body["recent_events"][0]["kind"] == "logout"
    assert body["active_sessions"] == []


def test_wrong_or_missing_password_is_rejected(client):
    assert fetch(client, "nope").status_code == 401
    assert client.get("/api/admin/logins").status_code == 401


def test_admin_is_switched_off_without_a_password(client, monkeypatch):
    monkeypatch.delenv("LEADS_ADMIN_PASSWORD")
    assert fetch(client).status_code == 404
