"""Accounts and login sessions. Pure business logic, no AI.

A session is an opaque random token. The browser holds the token; the database holds only its SHA-256.
"""
import hashlib
import secrets
import sqlite3
import time

from app.schemas.auth import UserPublic

SESSION_LIFETIME_SECONDS = 30 * 24 * 3600


class EmailTakenError(Exception):
    """An account with this email already exists."""


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_user(conn: sqlite3.Connection, name: str, email: str, password_hash: str) -> UserPublic:
    try:
        with conn:
            cursor = conn.execute(
                "INSERT INTO users (email, name, password_hash) VALUES (?, ?, ?)", (email, name, password_hash)
            )
    except sqlite3.IntegrityError as exc:  # UNIQUE(email): also covers two simultaneous registrations
        raise EmailTakenError from exc
    return UserPublic(id=cursor.lastrowid, email=email, name=name)


def find_user_with_hash(conn: sqlite3.Connection, email: str) -> tuple[UserPublic, str] | None:
    row = conn.execute("SELECT id, email, name, password_hash FROM users WHERE email = ?", (email,)).fetchone()
    if row is None:
        return None
    return UserPublic(id=row["id"], email=row["email"], name=row["name"]), row["password_hash"]


def create_session(conn: sqlite3.Connection, user_id: int) -> str:
    """Returns the raw token to put in the cookie. Expired sessions are cleaned up along the way."""
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    with conn:
        conn.execute("DELETE FROM sessions WHERE expires_at <= ?", (now,))
        conn.execute(
            "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
            (_hash_token(token), user_id, now + SESSION_LIFETIME_SECONDS),
        )
    return token


def get_user_by_session(conn: sqlite3.Connection, token: str) -> UserPublic | None:
    row = conn.execute(
        "SELECT u.id, u.email, u.name FROM sessions s JOIN users u ON u.id = s.user_id "
        "WHERE s.token_hash = ? AND s.expires_at > ?",
        (_hash_token(token), int(time.time())),
    ).fetchone()
    return UserPublic(**dict(row)) if row else None


def delete_session(conn: sqlite3.Connection, token: str) -> None:
    with conn:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash_token(token),))
