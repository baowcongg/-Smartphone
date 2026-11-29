"""Password hashing with scrypt from the standard library (no extra dependency).

Stored format: scrypt$N$r$p$salt_hex$hash_hex, so the cost parameters can be raised later without
invalidating existing hashes.
"""
import hashlib
import hmac
import os

_N, _R, _P = 2**14, 8, 1  # ~16 MB and tens of milliseconds per hash
_KEY_LENGTH = 32
_SALT_LENGTH = 16


def _derive(password: str, salt: bytes, n: int, r: int, p: int) -> bytes:
    return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=_KEY_LENGTH)


def hash_password(password: str) -> str:
    salt = os.urandom(_SALT_LENGTH)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${_derive(password, salt, _N, _R, _P).hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Constant-time check; a malformed stored value is simply a mismatch."""
    try:
        scheme, n, r, p, salt_hex, hash_hex = stored.split("$")
        if scheme != "scrypt":
            return False
        candidate = _derive(password, bytes.fromhex(salt_hex), int(n), int(r), int(p))
        return hmac.compare_digest(candidate, bytes.fromhex(hash_hex))
    except (ValueError, TypeError):
        return False


# Verified against when the email is unknown, so login takes about as long for existing and missing accounts.
DUMMY_HASH = hash_password("not-a-real-password")
