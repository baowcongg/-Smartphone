"""Owner-only view of who is signed in and the login history (HTTP Basic, any username)."""
import secrets
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.core.config import admin_password
from app.db.session import get_conn
from app.repositories import login_event_repository as login_events

router = APIRouter(prefix="/api/admin")
_basic = HTTPBasic(auto_error=False)


def require_admin(credentials: Annotated[HTTPBasicCredentials | None, Depends(_basic)]) -> None:
    expected = admin_password()
    if expected is None:
        raise HTTPException(status_code=404, detail="Not Found")  # switched off: indistinguishable from no such route
    given = credentials.password if credentials else ""
    if not secrets.compare_digest(given.encode("utf-8"), expected.encode("utf-8")):
        # No WWW-Authenticate header on purpose: the SPA shows its own form instead of the browser's popup.
        raise HTTPException(status_code=401, detail="Sai mật khẩu quản trị")


@router.get("/logins", dependencies=[Depends(require_admin)])
def logins(
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> dict:
    sessions = login_events.active_sessions(conn)
    return {
        "active_users": len({s["user_id"] for s in sessions}),
        "active_sessions": sessions,
        "recent_events": login_events.recent_events(conn, limit),
    }
