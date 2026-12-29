"""Runs a Claude tool call against the local DB. Raises ToolError for bad input / unknown product."""
import json
import sqlite3

from pydantic import ValidationError

from app.services.chat_tool_definitions import TOOL_INPUT_MODELS
from app.schemas.product import Product
from app.repositories.product_repository import get_product_detail, search_products


class ToolError(Exception):
    """Reported back to the model as an is_error tool_result so it can recover."""


def execute_tool(conn: sqlite3.Connection, name: str, raw_input: object) -> tuple[str, list[Product]]:
    """Returns (JSON text for the model, products to render as cards)."""
    model = TOOL_INPUT_MODELS.get(name)
    if model is None:
        raise ToolError(f"Tool không tồn tại: {name}")
    try:
        args = model.model_validate(raw_input)
    except ValidationError as exc:
        raise ToolError(f"Tham số không hợp lệ: {exc.errors(include_url=False, include_context=False)}") from exc

    if name == "search_products":
        products = search_products(conn, args, category=args.category)
        if not products and "category" not in args.model_fields_set and args.model:
            # A named product without a category: the default is phones, so "AirPods" would look unavailable.
            products = search_products(conn, args, category=None)
        return json.dumps({"products": [p.model_dump() for p in products]}, ensure_ascii=False), products
    product = get_product_detail(conn, args.product_id)
    if product is None:
        raise ToolError("Không tìm thấy sản phẩm")
    return product.model_dump_json(), [product]
