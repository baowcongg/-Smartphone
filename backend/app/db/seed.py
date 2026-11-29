"""Idempotent seed: wipes products and reinserts. Leads and messages are untouched.

Run: python -m app.db.seed
"""
import sqlite3

from app.core.config import database_path
from app.db.session import open_database
from app.db.seed_data import SEED_PHONES
from app.db.seed_product_image import phone_photo_url

PLACEHOLDER_IMAGE = "/phones/placeholder.svg"


def seed_products(conn: sqlite3.Connection) -> int:
    with conn:  # one transaction
        conn.execute("DELETE FROM products")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = 'products'")
        for phone in SEED_PHONES:
            conn.execute(
                """INSERT INTO products
                   (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url, featured, category)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    phone.brand, phone.model, phone.ram_gb, phone.rom_gb, phone.color, phone.condition,
                    phone.retail_price, phone.stock, phone.image_url or phone_photo_url(phone.brand, phone.model) or PLACEHOLDER_IMAGE, int(phone.featured), phone.category,
                ),
            )
    return conn.execute("SELECT count(*) FROM products").fetchone()[0]


if __name__ == "__main__":
    path = database_path()
    conn = open_database(path)
    print(f"Seeded {seed_products(conn)} products into {path}")
    conn.close()
