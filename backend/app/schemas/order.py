"""Request/response models for checkout (POST /api/orders) and order lookup (GET /api/orders/lookup)."""
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

# Vietnamese numbers: 0xxxxxxxxx, 84xxxxxxxxx or +84xxxxxxxxx (10 digits after the prefix rules).
_PHONE = re.compile(r"^(0|\+?84)\d{9}$")
_PHONE_SEPARATORS = re.compile(r"[\s.\-]")


def normalize_phone_number(value: str) -> str:
    """Strip separators and validate; raises ValueError for anything that is not a Vietnamese number."""
    digits = _PHONE_SEPARATORS.sub("", value)
    if not _PHONE.match(digits):
        raise ValueError("Số điện thoại không hợp lệ")
    return digits


def canonical_phone(digits: str) -> str:
    """0901234567, 84901234567 and +84901234567 are the same number; compare them in the 0xxxxxxxxx form."""
    return "0" + digits.removeprefix("+").removeprefix("84") if not digits.startswith("0") else digits


class OrderItemInput(BaseModel):
    """Only id and quantity: the unit price is always read from the database, never from the client."""

    model_config = ConfigDict(extra="forbid")

    product_id: int = Field(ge=1)
    quantity: int = Field(ge=1, le=1000)


class CreateOrderInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    customer_name: str = Field(min_length=1, max_length=100)
    phone: str = Field(max_length=20)
    address: str = Field(min_length=5, max_length=300)
    note: str | None = Field(None, max_length=500)
    items: list[OrderItemInput] = Field(min_length=1, max_length=50)
    voucher_code: str | None = Field(None, max_length=40)

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        return normalize_phone_number(value)


class OrderConfirmation(BaseModel):
    order_id: int
    total: int
    item_count: int
    discount: int = 0


class OrderLookupInput(BaseModel):
    """Query of GET /api/orders/lookup: the order id plus the phone used at checkout (both must match)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    order_id: int = Field(ge=1)
    phone: str = Field(max_length=20)

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        return normalize_phone_number(value)


class OrderLineOut(BaseModel):
    product_id: int
    product_name: str
    unit_price: int
    quantity: int


class OrderDetail(BaseModel):
    order_id: int
    customer_name: str
    address: str
    note: str | None
    total: int
    created_at: str
    items: list[OrderLineOut]
    voucher_code: str | None = None
    discount: int = 0
