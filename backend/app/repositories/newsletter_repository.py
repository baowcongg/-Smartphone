import sqlite3


def add_subscriber(conn: sqlite3.Connection, email: str) -> None:
    """Subscribing twice is a no-op and keeps the original date."""
    with conn:
        conn.execute("INSERT OR IGNORE INTO newsletter_subscribers (email) VALUES (?)", (email,))
