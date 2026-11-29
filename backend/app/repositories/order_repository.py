"""Order placement. Pure business logic, no AI.

Prices come from the products table (retail price), never from the request. Stock is decremented with a
guarded UPDATE inside one transaction, so a failure on any line leaves stock and orders untouched.
"""
import sqlite3

from app.repositories.voucher_repository import VoucherRejectedError, compute_discount, consume_voucher
from app.schemas.order import (
    CreateOrderInput,
    OrderConfirmation,
    OrderDetail,
    OrderItemInput,
    OrderLineOut,
    canonical_phone,
)


class OrderRejectedError(Exception):
    """The order cannot be placed; `message` is safe to show to the customer."""

    def __init__(self, message: str, *, status_code: int) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _merge_quantities(items: list[OrderItemInput]) -> dict[int, int]:
    """Same product listed twice becomes one line with the summed quantity."""
    merged: dict[int, int] = {}
    for item in items:
        merged[item.product_id] = merged.get(item.product_id, 0) + item.quantity
    return merged


def subtotal_of(conn: sqlite3.Connection, items: list[OrderItemInput]) -> int:
    """Catalog price of the cart (read-only; stock is not touched). Used to preview voucher discounts."""
    total = 0
    for product_id, quantity in _merge_quantities(items).items():
        row = conn.execute("SELECT retail_price FROM products WHERE id = ?", (product_id,)).fetchone()
        if row is None:
            raise OrderRejectedError("Sản phẩm không tồn tại hoặc đã ngừng bán", status_code=422)
        total += row["retail_price"] * quantity
    return total


def create_order(
    conn: sqlite3.Connection, order: CreateOrderInput, user_id: int | None = None
) -> OrderConfirmation:
    lines = _merge_quantities(order.items)
    with conn:  # commits on success, rolls back on any exception below
        total = 0
        priced: list[tuple[int, str, int, int]] = []  # product_id, name, unit_price, quantity
        for product_id, quantity in lines.items():
            row = conn.execute(
                "SELECT brand, model, retail_price FROM products WHERE id = ?", (product_id,)
            ).fetchone()
            if row is None:
                raise OrderRejectedError("Sản phẩm không tồn tại hoặc đã ngừng bán", status_code=422)
            name = f"{row['brand']} {row['model']}"
            # Guarded decrement: zero rows updated means not enough stock (also covers concurrent orders).
            updated = conn.execute(
                "UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?",
                (quantity, product_id, quantity),
            )
            if updated.rowcount == 0:
                raise OrderRejectedError(f"{name} không đủ hàng trong kho", status_code=409)
            priced.append((product_id, name, row["retail_price"], quantity))
            total += row["retail_price"] * quantity

        voucher_code, discount = None, 0
        if order.voucher_code:
            try:
                voucher_code, discount = compute_discount(conn, order.voucher_code, total)
                consume_voucher(conn, voucher_code)
            except VoucherRejectedError as exc:
                raise OrderRejectedError(exc.message, status_code=422) from exc
        total -= discount

        cursor = conn.execute(
            "INSERT INTO orders (customer_name, phone, address, note, total, voucher_code, discount, user_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (order.customer_name, order.phone, order.address, order.note or None, total, voucher_code, discount, user_id),
        )
        order_id = cursor.lastrowid
        conn.executemany(
            "INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity) VALUES (?, ?, ?, ?, ?)",
            [(order_id, pid, name, price, qty) for pid, name, price, qty in priced],
        )
    return OrderConfirmation(order_id=order_id, total=total, item_count=sum(lines.values()), discount=discount)


def find_order(conn: sqlite3.Connection, order_id: int, phone: str) -> OrderDetail | None:
    """The order only if the phone matches the one used at checkout; a wrong id and a wrong phone look the same,
    so the endpoint cannot be used to discover which order ids exist."""
    row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None or canonical_phone(row["phone"]) != canonical_phone(phone):
        return None
    return _to_detail(conn, row)


def list_orders_for_user(conn: sqlite3.Connection, user_id: int) -> list[OrderDetail]:
    """Orders placed while signed in as this user, newest first."""
    rows = conn.execute("SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()
    return [_to_detail(conn, row) for row in rows]


def _to_detail(conn: sqlite3.Connection, row: sqlite3.Row) -> OrderDetail:
    lines = conn.execute(
        "SELECT product_id, product_name, unit_price, quantity FROM order_items WHERE order_id = ? ORDER BY rowid", (row["id"],)
    ).fetchall()
    return OrderDetail(
        order_id=row["id"], customer_name=row["customer_name"], address=row["address"], note=row["note"],
        total=row["total"], created_at=row["created_at"], voucher_code=row["voucher_code"],
        discount=row["discount"], items=[OrderLineOut(**dict(line)) for line in lines],
    )
