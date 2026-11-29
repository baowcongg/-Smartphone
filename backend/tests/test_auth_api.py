"""Register / login / logout / me, session storage and password hashing."""
import pytest
from fastapi.testclient import TestClient

from app.api.v1.auth import SESSION_COOKIE, login_limiter, register_limiter
from app.db.session import get_conn
from app.main import app
from app.services.password_hasher import hash_password, verify_password

ACCOUNT = {"name": "Nguyễn Văn A", "email": "a@example.com", "password": "correct horse"}


@pytest.fixture
def client(conn):
    def override():
        yield conn

    app.dependency_overrides[get_conn] = override
    login_limiter._hits.clear()
    register_limiter._hits.clear()
    yield TestClient(app)
    app.dependency_overrides.clear()


def register(client, **overrides):
    return client.post("/api/auth/register", json={**ACCOUNT, **overrides})


def login(client, email=ACCOUNT["email"], password=ACCOUNT["password"]):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_register_signs_in_and_never_returns_the_hash(client):
    res = register(client)
    assert res.status_code == 201
    assert res.json() == {"id": 1, "email": "a@example.com", "name": "Nguyễn Văn A"}
    assert client.get("/api/auth/me").json()["email"] == "a@example.com"


def test_password_is_stored_hashed_and_token_is_stored_as_digest(client, conn):
    register(client)
    stored = conn.execute("SELECT password_hash FROM users").fetchone()[0]
    assert stored.startswith("scrypt$") and ACCOUNT["password"] not in stored
    token = client.cookies.get(SESSION_COOKIE)
    assert conn.execute("SELECT count(*) FROM sessions WHERE token_hash = ?", (token,)).fetchone()[0] == 0
    assert conn.execute("SELECT count(*) FROM sessions").fetchone()[0] == 1


def test_session_cookie_is_httponly_and_lax(client):
    header = register(client).headers["set-cookie"].lower()
    assert "httponly" in header and "samesite=lax" in header and "path=/" in header


def test_duplicate_email_is_409_ignoring_case(client):
    assert register(client).status_code == 201
    assert register(client, email="A@Example.COM").status_code == 409


def test_email_is_normalized_so_login_works_with_any_case(client):
    register(client, email="  Mixed@Example.com ")
    client.cookies.clear()
    assert login(client, email="MIXED@example.COM").status_code == 200


@pytest.mark.parametrize(
    "overrides",
    [
        {"email": "not-an-email"},
        {"email": "a@b"},
        {"password": "short"},
        {"password": "x" * 129},
        {"name": "   "},
        {"role": "admin"},
    ],
    ids=["bad-email", "no-tld", "short-password", "huge-password", "blank-name", "extra-field"],
)
def test_register_rejects_invalid_input(client, conn, overrides):
    assert register(client, **overrides).status_code == 422
    assert conn.execute("SELECT count(*) FROM users").fetchone()[0] == 0


def test_login_success_and_wrong_credentials_look_identical(client):
    register(client)
    client.cookies.clear()
    wrong_password = login(client, password="wrong password")
    unknown_email = login(client, email="nobody@example.com")
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()  # no hint which emails exist
    assert client.get("/api/auth/me").status_code == 401

    assert login(client).status_code == 200
    assert client.get("/api/auth/me").json()["name"] == "Nguyễn Văn A"


def test_me_without_or_with_garbage_cookie_is_401(client):
    assert client.get("/api/auth/me").status_code == 401
    client.cookies.set(SESSION_COOKIE, "forged-token")
    assert client.get("/api/auth/me").status_code == 401


def test_logout_ends_the_session_and_the_old_cookie_is_dead(client):
    register(client)
    old_token = client.cookies.get(SESSION_COOKIE)
    assert client.post("/api/auth/logout").status_code == 204
    assert client.get("/api/auth/me").status_code == 401

    client.cookies.set(SESSION_COOKIE, old_token)  # replaying the stolen/old cookie
    assert client.get("/api/auth/me").status_code == 401


def test_logout_without_session_is_harmless(client):
    assert client.post("/api/auth/logout").status_code == 204


def test_expired_session_is_rejected(client, conn):
    register(client)
    conn.execute("UPDATE sessions SET expires_at = 1")
    conn.commit()
    assert client.get("/api/auth/me").status_code == 401


def test_each_login_gets_its_own_session(client, conn):
    register(client)
    login(client)
    assert conn.execute("SELECT count(*) FROM sessions").fetchone()[0] == 2


def test_login_is_rate_limited_per_ip(client):
    register(client)
    codes = [login(client, password="wrong password").status_code for _ in range(11)]
    assert codes[:10] == [401] * 10
    assert codes[10] == 429


def test_register_is_rate_limited_per_ip(client):
    codes = [register(client, email=f"user{i}@example.com").status_code for i in range(6)]
    assert codes == [201] * 5 + [429]


def test_password_hasher_roundtrip_and_salting():
    first, second = hash_password("s3cret-pass"), hash_password("s3cret-pass")
    assert first != second  # random salt
    assert verify_password("s3cret-pass", first)
    assert not verify_password("S3cret-pass", first)


@pytest.mark.parametrize("stored", ["", "plaintext", "bcrypt$1$2$3$aa$bb", "scrypt$x$8$1$zz$zz", "scrypt$16384$8$1$00$00"])
def test_verify_password_treats_malformed_hashes_as_mismatch(stored):
    assert verify_password("anything", stored) is False
