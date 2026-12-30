"""Newsletter sign-up from the site footer."""
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from app.db.session import get_conn
from app.repositories.newsletter_repository import add_subscriber
from app.schemas.newsletter import NewsletterInput, NewsletterResult
from app.services.chat_rate_limiter import RateLimiter
from app.services.client_ip import client_ip

router = APIRouter(prefix="/api")

# The 10% voucher the footer promises; seeded in app/db/seed_vouchers.py.
WELCOME_VOUCHER = "GIAM10"

newsletter_limiter = RateLimiter(max_requests=5, window_seconds=60)


@router.post("/newsletter", status_code=201)
def subscribe(
    body: NewsletterInput,
    request: Request,
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
) -> NewsletterResult:
    """The answer is the same for a known email, so nobody can probe who is subscribed. No mail is sent."""
    if not newsletter_limiter.allow(client_ip(request)):
        raise HTTPException(status_code=429, detail="Thao tác quá nhanh, vui lòng thử lại sau ít phút")
    add_subscriber(conn, body.email)
    return NewsletterResult(voucher_code=WELCOME_VOUCHER)
