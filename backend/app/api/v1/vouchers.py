import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.db.session import get_conn
from app.repositories.order_repository import OrderRejectedError, subtotal_of
from app.repositories.voucher_repository import VoucherRejectedError, compute_discount
from app.schemas.voucher import VoucherCheckInput, VoucherCheckResult

router = APIRouter(prefix="/api")


@router.post("/vouchers/check")
def check_voucher(
    body: VoucherCheckInput,
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
) -> VoucherCheckResult:
    """Previews the discount for the cart; nothing is consumed until the order is placed."""
    try:
        subtotal = subtotal_of(conn, body.items)
        code, discount = compute_discount(conn, body.code, subtotal)
    except OrderRejectedError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    except VoucherRejectedError as exc:
        raise HTTPException(status_code=422, detail=exc.message) from exc
    return VoucherCheckResult(code=code, discount=discount, subtotal=subtotal, total=subtotal - discount)
