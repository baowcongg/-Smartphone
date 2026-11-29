"""First start on a fresh database (new deployment): load the catalog. Never touches a database that has products,
because seeding wipes the table and would reset stock after real orders."""
import sqlite3

from app.db.seed import seed_products


def seed_catalog_if_empty(conn: sqlite3.Connection) -> int:
    """Returns the number of products seeded (0 when the catalog already existed)."""
    if conn.execute("SELECT count(*) FROM products").fetchone()[0] > 0:
        return 0
    return seed_products(conn)
