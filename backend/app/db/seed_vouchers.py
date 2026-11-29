"""Default vouchers. Inserted only when missing, so edits to existing rows (usage counts, limits) survive restarts."""
import sqlite3

# code, kind, value, min_order, max_discount, usage_limit, description
DEFAULT_VOUCHERS: list[tuple[str, str, int, int, int | None, int | None, str]] = [
    ("GIAM10", "percent", 10, 0, 500_000, None, "Giảm 10%, tối đa 500.000đ"),
    ("NEWUSER", "percent", 15, 1_000_000, 300_000, None, "Khách mới giảm 15%, tối đa 300.000đ, đơn từ 1.000.000đ"),
    ("GIAM50K", "fixed", 50_000, 500_000, None, None, "Giảm 50.000đ cho đơn từ 500.000đ"),
    ("GIAM200K", "fixed", 200_000, 5_000_000, None, None, "Giảm 200.000đ cho đơn từ 5.000.000đ"),
    ("VIP5", "percent", 5, 10_000_000, None, 100, "Giảm 5% cho đơn từ 10.000.000đ (100 lượt)"),
]


def ensure_default_vouchers(conn: sqlite3.Connection) -> None:
    with conn:
        conn.executemany(
            """INSERT OR IGNORE INTO vouchers (code, kind, value, min_order, max_discount, usage_limit, description)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            DEFAULT_VOUCHERS,
        )
