"""The visitor's IP address, for rate limiting and the login history."""
import ipaddress
import secrets

from fastapi import Request

from app.core.config import origin_secret

SECRET_HEADER = "x-origin-secret"


def client_ip(request: Request) -> str:
    """Behind the Vercel proxy the connection IP is Vercel's, shared by every visitor; the real one is the first entry
    of X-Forwarded-For (Vercel sets it, Cloudflare and nginx append to it). This server is also reachable directly,
    where that header can be forged, so it is only believed next to the secret that vercel.json adds."""
    if _from_vercel(request):
        forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        try:
            return str(ipaddress.ip_address(forwarded))
        except ValueError:
            pass
    return request.client.host if request.client else "unknown"


def _from_vercel(request: Request) -> bool:
    expected = origin_secret()
    received = request.headers.get(SECRET_HEADER, "")
    # Compared as bytes: compare_digest raises on non-ASCII strings.
    return expected is not None and secrets.compare_digest(received.encode(), expected.encode())
