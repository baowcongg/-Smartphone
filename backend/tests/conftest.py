import sqlite3
import pytest

from app.db.session import open_database

FIXTURE_PRODUCTS = [
    ("Apple", "iPhone 15", 6, 128, "new", 20_000_000, 100),
    ("Apple", "iPhone 15 Pro", 8, 256, "new", 28_000_000, 5),
    ("Apple", "iPhone 12", 4, 64, "used", 7_000_000, 0),
    ("Samsung", "Galaxy S24", 8, 256, "new", 19_000_000, 30),
    ("Xiaomi", "Redmi Note 13", 8, 256, "new", 5_800_000, 200),
    ("Xiaomi", "Redmi 150", 4, 64, "new", 3_000_000, 10),
]


@pytest.fixture(autouse=True)
def _no_login_csv(monkeypatch):
    """Tests must not write login rows into the real backend/data folder."""
    monkeypatch.setenv("LOGIN_LOG_CSV", "off")


def build_fixture_conn() -> sqlite3.Connection:
    conn = open_database(":memory:")
    for brand, model, ram, rom, condition, price, stock in FIXTURE_PRODUCTS:
        conn.execute(
            "INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url) "
            "VALUES (?, ?, ?, ?, 'Đen', ?, ?, ?, '/phones/placeholder.svg')",
            (brand, model, ram, rom, condition, price, stock),
        )
    conn.commit()
    return conn


@pytest.fixture
def conn() -> sqlite3.Connection:
    connection = build_fixture_conn()
    yield connection
    connection.close()
