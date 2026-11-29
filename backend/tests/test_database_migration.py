"""A database created before the `featured` column existed must be upgraded in place on open."""
import sqlite3

from app.db.session import open_database

OLD_PRODUCTS_TABLE = """
CREATE TABLE products (
  id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, model TEXT NOT NULL, ram_gb INTEGER NOT NULL,
  rom_gb INTEGER NOT NULL, color TEXT NOT NULL, condition TEXT NOT NULL, retail_price INTEGER NOT NULL,
  stock INTEGER NOT NULL, image_url TEXT NOT NULL
)
"""


def _create_old_database(path: str) -> None:
    conn = sqlite3.connect(path)
    conn.execute(OLD_PRODUCTS_TABLE)
    conn.execute("INSERT INTO products VALUES (1, 'Apple', 'iPhone 15', 6, 128, 'Đen', 'new', 21990000, 5, '/x.png')")
    conn.commit()
    conn.close()


def test_existing_products_gain_the_column_and_stay_featured(tmp_path):
    path = str(tmp_path / "old.db")
    _create_old_database(path)

    conn = open_database(path)
    assert conn.execute("SELECT featured FROM products WHERE id = 1").fetchone()[0] == 1
    conn.close()


def test_opening_twice_is_harmless_and_new_rows_default_to_search_only(tmp_path):
    path = str(tmp_path / "old.db")
    _create_old_database(path)
    open_database(path).close()

    conn = open_database(path)
    conn.execute("INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url) "
                 "VALUES ('Apple', 'iPhone 16', 8, 128, 'Đen', 'new', 24990000, 1, '/y.png')")
    assert conn.execute("SELECT featured FROM products WHERE model = 'iPhone 16'").fetchone()[0] == 0
    assert conn.execute("SELECT featured FROM products WHERE model = 'iPhone 15'").fetchone()[0] == 1
    conn.close()


def test_database_with_pre_voucher_orders_table_is_upgraded(tmp_path):
    """Orders created before vouchers and accounts-on-orders gain voucher_code, discount and user_id."""
    path = str(tmp_path / "old_orders.db")
    old = sqlite3.connect(path)
    old.execute(
        "CREATE TABLE orders (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_name TEXT NOT NULL, phone TEXT NOT NULL, "
        "address TEXT NOT NULL, note TEXT, total INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT (datetime('now')))"
    )
    old.execute("INSERT INTO orders (customer_name, phone, address, total) VALUES ('A', '0901234567', 'addr 12345', 100)")
    old.commit()
    old.close()

    conn = open_database(path)
    row = conn.execute("SELECT voucher_code, discount, user_id FROM orders WHERE id = 1").fetchone()
    assert tuple(row) == (None, 0, None)
    assert conn.execute("SELECT count(*) FROM vouchers").fetchone()[0] > 0
