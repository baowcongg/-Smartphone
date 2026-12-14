"""Pydantic models shared by the debug API and (later) the Claude tool definitions."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["phone", "tablet", "laptop", "audio", "accessory"]
MAX_SEARCH_LIMIT = 20
MAX_LIST_LIMIT = 100  # storefront category pages may list more than the chatbot tool returns
DEFAULT_SEARCH_LIMIT = 5


class SearchProductsInput(BaseModel):
    """Input of search_products. Field descriptions are shown to the LLM as tool docs (Vietnamese)."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    brand: str | None = Field(None, min_length=1, max_length=50, description="Hãng: Apple, Samsung, Xiaomi, OPPO...")
    model: str | None = Field(None, min_length=1, max_length=80, description="Tên dòng máy, ví dụ 'iPhone 15', 'Galaxy S24'")
    min_price: int | None = Field(None, ge=0, description="Giá lẻ tối thiểu (VND)")
    max_price: int | None = Field(None, ge=0, description="Giá lẻ tối đa (VND)")
    ram_gb: int | None = Field(None, ge=1, description="RAM (GB)")
    rom_gb: int | None = Field(None, ge=1, description="Bộ nhớ trong (GB)")
    condition: Literal["new", "used"] | None = Field(None, description="new = mới, used = đã qua sử dụng")
    in_stock_only: bool = Field(True, description="Chỉ máy còn hàng (mặc định true)")
    limit: int = Field(DEFAULT_SEARCH_LIMIT, ge=1, le=MAX_SEARCH_LIMIT, description="Số kết quả tối đa, mặc định 5")
    category: Category = Field(
        "phone",
        description="Danh mục: phone = điện thoại (mặc định), tablet = máy tính bảng, laptop, "
        "audio = tai nghe/loa/micro, accessory = phụ kiện (ốp lưng, cường lực, sạc, cáp, thẻ nhớ)",
    )


class ProductListInput(SearchProductsInput):
    """Query of GET /api/products: the chatbot's search filters plus storefront-only options.

    Kept as a subclass so the extra fields never reach the LLM tool schema built from SearchProductsInput.
    """

    limit: int = Field(DEFAULT_SEARCH_LIMIT, ge=1, le=MAX_LIST_LIMIT, description="Số kết quả tối đa, mặc định 5")
    featured_only: bool = Field(False, description="Only products listed in the homepage sections")
    category: Category | None = Field(None, description="Limit to one product category; omit for all")


class TextSearchInput(BaseModel):
    """Query of GET /api/products/search (storefront search box); not exposed to the LLM."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    q: str = Field(..., min_length=1, max_length=80)
    limit: int = Field(40, ge=1, le=300)  # a whole brand ("Apple") has well over 100 rows
    category: Category | None = Field(None, description="Limit to one product category; omit for all")


class BrandModels(BaseModel):
    brand: str
    models: list[str]


class Product(BaseModel):
    id: int
    brand: str
    model: str
    ram_gb: int
    rom_gb: int
    color: str
    condition: Literal["new", "used"]
    retail_price: int
    stock: int
    image_url: str
    category: Category = "phone"
