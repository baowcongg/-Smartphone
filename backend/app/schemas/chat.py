"""Request/response bodies of POST /api/chat."""
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.product import Product

MAX_MESSAGE_CHARS = 500


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    message: str = Field(..., min_length=1, max_length=MAX_MESSAGE_CHARS)
    session_id: str = Field(..., pattern=r"^[A-Za-z0-9_-]{8,64}$")


class Source(BaseModel):
    """A retrieved document the answer was grounded on."""

    source: str
    excerpt: str
    score: float


class ChatResponse(BaseModel):
    reply: str
    products: list[Product]
    sources: list[Source] = []
