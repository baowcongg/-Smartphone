"""Login history and currently signed-in accounts. Pure business logic, no AI."""
import sqlite3
import time

from app.repositories.user_repository import SESSION_LIFETIME_SECONDS

MAX_USER_AGENT_LENGTH = 300
MAX_EMAIL_LENGTH = 254


def record_event(
    conn: sqlite3.Connection, kind: str, email: str, user_id: int | None, ip: str, user_agent: str
) -> None:
    """Never stores passwords. The user agent is client-controlled, so it is length-capped."""
    with conn:
        conn.execute(
            "INSERT INTO login_events (user_id, email, kind, ip, user_agent) VALUES (?, ?, ?, ?, ?)",
            (user_id, email[:MAX_EMAIL_LENGTH], kind, ip, user_agent[:MAX_USER_AGENT_LENGTH]),
        )


def recent_events(conn: sqlite3.Connection, limit: int = 100) -> list[dict]:
    rows = conn.execute(
        "SELECT id, user_id, email, kind, ip, user_agent, created_at FROM login_events ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [dict(row) for row in rows]


def active_sessions(conn: sqlite3.Connection) -> list[dict]:
    """Accounts with an unexpired session. A session lasts 30 days, so `signed_in_at` is derived from its expiry."""
    now = int(time.time())
    rows = conn.execute(
        "SELECT u.id AS user_id, u.name, u.email, s.expires_at FROM sessions s JOIN users u ON u.id = s.user_id "
        "WHERE s.expires_at > ? ORDER BY s.expires_at DESC",
        (now,),
    ).fetchall()
    return [
        {
            "user_id": r["user_id"], "name": r["name"], "email": r["email"],
            "signed_in_at": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(r["expires_at"] - SESSION_LIFETIME_SECONDS)),
        }
        for r in rows
    ]
