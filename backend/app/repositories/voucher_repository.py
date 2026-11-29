"""Voucher rules. The discount is always computed from the server-side subtotal, never from the client."""
import sqlite3
from datetime import datetime


class VoucherRejectedError(Exception):
    """Voucher cannot be applied; `message` is safe to show to the customer."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def compute_discount(conn: sqlite3.Connection, code: str, subtotal: int) -> tuple[str, int]:
    """Returns (canonical code, discount in VND) or raises VoucherRejectedError."""
    row = conn.execute("SELECT * FROM vouchers WHERE code = ?", (code.strip(),)).fetchone()
    if row is None:
        raise VoucherRejectedError("Mã giảm giá không tồn tại")
    if row["expires_at"] and datetime.fromisoformat(row["expires_at"]) < datetime.now():
        raise VoucherRejectedError("Mã giảm giá đã hết hạn")
    if row["usage_limit"] is not None and row["used_count"] >= row["usage_limit"]:
        raise VoucherRejectedError("Mã giảm giá đã hết lượt sử dụng")
    if subtotal < row["min_order"]:
        minimum = f"{row['min_order']:,}".replace(",", ".")
        raise VoucherRejectedError(f"Đơn hàng tối thiểu {minimum}đ để dùng mã này")
    if row["kind"] == "percent":
        discount = subtotal * row["value"] // 100
        if row["max_discount"] is not None:
            discount = min(discount, row["max_discount"])
    else:
        discount = row["value"]
    return row["code"], min(discount, subtotal)


def consume_voucher(conn: sqlite3.Connection, code: str) -> None:
    """Counts one use. The guarded UPDATE keeps concurrent orders from exceeding usage_limit."""
    updated = conn.execute(
        "UPDATE vouchers SET used_count = used_count + 1 "
        "WHERE code = ? AND (usage_limit IS NULL OR used_count < usage_limit)",
        (code,),
    )
    if updated.rowcount == 0:
        raise VoucherRejectedError("Mã giảm giá đã hết lượt sử dụng")
