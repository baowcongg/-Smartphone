import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.db.session import get_conn
from app.repositories.order_repository import OrderRejectedError, create_order, find_order
from app.schemas.order import CreateOrderInput, OrderConfirmation, OrderDetail, OrderLookupInput

router = APIRouter(prefix="/api")


@router.post("/orders", status_code=201)
def place_order(
    order: CreateOrderInput,
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
) -> OrderConfirmation:
    """Checkout: validates stock, prices lines from the catalog, stores the order and reduces stock."""
    try:
        return create_order(conn, order)
    except OrderRejectedError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.get("/orders/lookup")
def lookup_order(
    query: Annotated[OrderLookupInput, Query()],
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
) -> OrderDetail:
    """Order tracking: needs both the order id and the checkout phone number."""
    order = find_order(conn, query.order_id, query.phone)
    if order is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy đơn hàng khớp mã đơn và số điện thoại")
    return order
