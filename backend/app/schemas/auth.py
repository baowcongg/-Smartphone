"""Request/response models for register, login and session lookup."""
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

# Deliberately simple: one @, no spaces, a dot in the domain. The real check is the user receiving mail.
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128  # bounds the work scrypt does per request


def _normalize_email(value: str) -> str:
    email = value.strip().lower()
    if len(email) > 254 or not _EMAIL.match(email):
        raise ValueError("Email không hợp lệ")
    return email


class RegisterInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    email: str
    password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)

    _check_email = field_validator("email")(_normalize_email)


class LoginInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str
    password: str = Field(min_length=1, max_length=MAX_PASSWORD_LENGTH)

    _check_email = field_validator("email")(_normalize_email)


class UserPublic(BaseModel):
    """What the client may see of an account: never the hash."""

    id: int
    email: str
    name: str
