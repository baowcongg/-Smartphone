"""Conversation history persistence (messages table)."""
import sqlite3

HISTORY_LIMIT = 10  # prior messages (5 exchanges) sent back to the model


def load_history(conn: sqlite3.Connection, session_id: str) -> list[dict[str, str]]:
    rows = conn.execute(
        "SELECT role, content FROM messages WHERE session_id = ? ORDER BY id DESC LIMIT ?",
        (session_id, HISTORY_LIMIT),
    ).fetchall()
    history = [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]
    while history and history[0]["role"] != "user":  # the API requires the first message to be from the user
        history.pop(0)
    return history


def save_exchange(conn: sqlite3.Connection, session_id: str, user_message: str, reply: str) -> None:
    conn.executemany(
        "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
        [(session_id, "user", user_message), (session_id, "assistant", reply)],
    )
    conn.commit()
