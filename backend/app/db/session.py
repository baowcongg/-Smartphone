"""SQLite connection handling: one short-lived connection per request."""
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from app.core.config import database_path
from app.db.models import SCHEMA_SQL
from app.db.seed_vouchers import ensure_default_vouchers


def open_database(db_path: str) -> sqlite3.Connection:
    """Open (creating file/dirs/schema if missing). Use ':memory:' in tests."""
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    # FastAPI runs a sync dependency and its endpoint on different threadpool threads. Each request owns
    # its own connection and uses it sequentially, so cross-thread use is safe.
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if db_path != ":memory:":
        conn.execute("PRAGMA journal_mode = WAL")
    conn.executescript(SCHEMA_SQL)
    _add_missing_columns(conn)
    ensure_default_vouchers(conn)
    return conn


def _add_missing_columns(conn: sqlite3.Connection) -> None:
    """CREATE TABLE IF NOT EXISTS never alters an existing table, so databases created before a column
    was introduced get it added here."""
    order_columns = {row["name"] for row in conn.execute("PRAGMA table_info(orders)")}
    if "voucher_code" not in order_columns:
        conn.execute("ALTER TABLE orders ADD COLUMN voucher_code TEXT")
        conn.execute("ALTER TABLE orders ADD COLUMN discount INTEGER NOT NULL DEFAULT 0 CHECK (discount >= 0)")
        conn.commit()
    if "user_id" not in order_columns:
        conn.execute("ALTER TABLE orders ADD COLUMN user_id INTEGER REFERENCES users (id) ON DELETE SET NULL")
        conn.commit()
    # Created here, not in SCHEMA_SQL: on an older database the column only exists after the ALTER above.
    conn.execute("CREATE INDEX IF NOT EXISTS idx_orders_user ON orders (user_id)")
    product_columns = {row["name"] for row in conn.execute("PRAGMA table_info(products)")}
    if "featured" not in product_columns:
        # Rows that already exist were the homepage catalog, so they stay featured.
        conn.execute("ALTER TABLE products ADD COLUMN featured INTEGER NOT NULL DEFAULT 0 CHECK (featured IN (0, 1))")
        conn.execute("UPDATE products SET featured = 1")
        conn.commit()
    if "category" not in product_columns:  # rows that already exist are all phones
        conn.execute("ALTER TABLE products ADD COLUMN category TEXT NOT NULL DEFAULT 'phone'")
        conn.commit()
    elif "CHECK (category IN" in conn.execute("SELECT sql FROM sqlite_master WHERE name = 'products'").fetchone()["sql"]:
        # Earlier databases carry a CHECK that rejects audio/accessory; swap in a column without it, keeping values.
        conn.execute("ALTER TABLE products ADD COLUMN category_unchecked TEXT NOT NULL DEFAULT 'phone'")
        conn.execute("UPDATE products SET category_unchecked = category")
        conn.execute("ALTER TABLE products DROP COLUMN category")
        conn.execute("ALTER TABLE products RENAME COLUMN category_unchecked TO category")
        conn.commit()


def get_conn() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency: one short-lived connection per request (sqlite connections are not thread-safe)."""
    conn = open_database(database_path())
    try:
        yield conn
    finally:
        conn.close()
