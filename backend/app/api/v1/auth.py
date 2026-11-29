"""Register, login, logout and "who am I". The session lives in an HttpOnly cookie."""
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response

from app.core.config import cookie_secure
from app.db.session import get_conn
from app.repositories import login_event_repository as login_events
from app.services import login_csv_logger
from app.repositories import user_repository as users
from app.schemas.auth import LoginInput, RegisterInput, UserPublic
from app.services.chat_rate_limiter import RateLimiter
from app.services.password_hasher import DUMMY_HASH, hash_password, verify_password

router = APIRouter(prefix="/api/auth")

SESSION_COOKIE = "session"

# Per client IP. Slows password guessing and mass sign-ups; in-memory, so it resets on restart.
login_limiter = RateLimiter(max_requests=10, window_seconds=60)
register_limiter = RateLimiter(max_requests=5, window_seconds=60)

Conn = Annotated[sqlite3.Connection, Depends(get_conn)]


def _throttle(limiter: RateLimiter, request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    if not limiter.allow(ip):
        raise HTTPException(status_code=429, detail="Thao tác quá nhanh, vui lòng thử lại sau ít phút")


def _record(conn: sqlite3.Connection, request: Request, kind: str, email: str, user_id: int | None) -> None:
    ip = request.client.host if request.client else ""
    user_agent = request.headers.get("user-agent", "")
    login_events.record_event(conn, kind, email, user_id, ip, user_agent)
    login_csv_logger.append_event(kind, email, ip, user_agent)


def _start_session(conn: sqlite3.Connection, response: Response, user: UserPublic) -> None:
    token = users.create_session(conn, user.id)
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=users.SESSION_LIFETIME_SECONDS,
        httponly=True,  # not readable from JavaScript, so an XSS bug cannot steal the session
        samesite="lax",  # not sent on cross-site POSTs, which blocks CSRF against these JSON endpoints
        secure=cookie_secure(),
        path="/",
    )


def current_user(conn: Conn, session: Annotated[str | None, Cookie()] = None) -> UserPublic | None:
    """Dependency for any endpoint that wants the signed-in user (None when anonymous)."""
    return users.get_user_by_session(conn, session) if session else None


@router.post("/register", status_code=201)
def register(body: RegisterInput, request: Request, response: Response, conn: Conn) -> UserPublic:
    _throttle(register_limiter, request)
    try:
        user = users.create_user(conn, body.name, body.email, hash_password(body.password))
    except users.EmailTakenError:
        raise HTTPException(status_code=409, detail="Email này đã được đăng ký") from None
    _start_session(conn, response, user)  # signed in straight after registering
    _record(conn, request, "register", user.email, user.id)
    return user


@router.post("/login")
def login(body: LoginInput, request: Request, response: Response, conn: Conn) -> UserPublic:
    _throttle(login_limiter, request)
    found = users.find_user_with_hash(conn, body.email)
    # Always run one scrypt verification so unknown emails cost the same time as wrong passwords.
    valid = verify_password(body.password, found[1] if found else DUMMY_HASH)
    if not found or not valid:
        _record(conn, request, "login_failed", body.email, found[0].id if found else None)
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không đúng")
    _start_session(conn, response, found[0])
    _record(conn, request, "login", found[0].email, found[0].id)
    return found[0]


@router.post("/logout", status_code=204)
def logout(
    request: Request, response: Response, conn: Conn, session: Annotated[str | None, Cookie()] = None
) -> None:
    if session:
        user = users.get_user_by_session(conn, session)
        if user:
            _record(conn, request, "logout", user.email, user.id)
        users.delete_session(conn, session)
    response.delete_cookie(SESSION_COOKIE, path="/")


@router.get("/me")
def me(user: Annotated[UserPublic | None, Depends(current_user)]) -> UserPublic:
    if user is None:
        raise HTTPException(status_code=401, detail="Chưa đăng nhập")
    return user
