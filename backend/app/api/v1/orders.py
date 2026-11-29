import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.v1.auth import current_user
from app.db.session import get_conn
from app.repositories.order_repository import OrderRejectedError, create_order, find_order, list_orders_for_user
from app.schemas.auth import UserPublic
from app.schemas.order import CreateOrderInput, OrderConfirmation, OrderDetail, OrderLookupInput

router = APIRouter(prefix="/api")


@router.post("/orders", status_code=201)
def place_order(
    order: CreateOrderInput,
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
    user: Annotated[UserPublic | None, Depends(current_user)],
) -> OrderConfirmation:
    """Checkout: validates stock, prices lines from the catalog, stores the order and reduces stock.
    A signed-in customer's order is linked to the account so it shows up in "my orders"."""
    try:
        return create_order(conn, order, user.id if user else None)
    except OrderRejectedError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.get("/orders/mine")
def my_orders(
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
    user: Annotated[UserPublic | None, Depends(current_user)],
) -> list[OrderDetail]:
    """Order history of the signed-in account, newest first."""
    if user is None:
        raise HTTPException(status_code=401, detail="Vui lòng đăng nhập để xem đơn hàng của bạn")
    return list_orders_for_user(conn, user.id)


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
