from pydantic import BaseModel, ConfigDict, Field

from app.schemas.order import OrderItemInput


class VoucherCheckInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    code: str = Field(min_length=1, max_length=40)
    items: list[OrderItemInput] = Field(min_length=1, max_length=50)


class VoucherCheckResult(BaseModel):
    code: str
    subtotal: int
    discount: int
    total: int
