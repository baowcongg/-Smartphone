"""Gemini tool schemas. search_products reuses the pydantic input model so API and tool never drift."""
from google.genai import types
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.product import SearchProductsInput


class ProductDetailInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_id: int = Field(..., ge=1, description="ID sản phẩm lấy từ kết quả search_products")


TOOL_INPUT_MODELS: dict[str, type[BaseModel]] = {
    "search_products": SearchProductsInput,
    "get_product_detail": ProductDetailInput,
}

_TOOL_DESCRIPTIONS = {
    "search_products": "Tìm sản phẩm trong kho (điện thoại, tablet, laptop, tai nghe/loa, phụ kiện) theo danh mục, hãng, "
    "dòng máy, khoảng giá, RAM, ROM, tình trạng mới/cũ. Trả về giá bán và tồn kho.",
    "get_product_detail": "Lấy chi tiết một sản phẩm (giá bán, tồn kho) theo product_id.",
}

# Same tools in the OpenAI function-calling shape (used for vLLM).
OPENAI_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": name,
            "description": _TOOL_DESCRIPTIONS[name],
            "parameters": model.model_json_schema(),
        },
    }
    for name, model in TOOL_INPUT_MODELS.items()
]

GEMINI_TOOL = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name=name,
            description=_TOOL_DESCRIPTIONS[name],
            parameters_json_schema=model.model_json_schema(),
        )
        for name, model in TOOL_INPUT_MODELS.items()
    ]
)
