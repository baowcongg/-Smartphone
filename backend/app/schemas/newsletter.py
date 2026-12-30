"""Request/response models for POST /api/newsletter."""
from pydantic import BaseModel, ConfigDict, field_validator

from app.schemas.auth import normalize_email


class NewsletterInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str

    _check_email = field_validator("email")(normalize_email)


class NewsletterResult(BaseModel):
    voucher_code: str
