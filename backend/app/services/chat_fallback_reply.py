"""Answer used when the AI advisor is unreachable: answer from the catalog and quote prices.

No model call is made, so it works without API credit. In order: a greeting is answered by asking how we can help;
a price range ("từ 15 đến 20 triệu") lists phones in that range; otherwise the products named in the message
(the longest run of words that matches something) are listed with their prices.
"""
import sqlite3

from app.repositories.product_repository import normalize_text, search_products, search_products_by_text
from app.schemas.product import Product, SearchProductsInput
from app.services.chat_fallback_greeting import greeting_reply, is_greeting
from app.services.chat_fallback_price_range import describe_range, parse_price_range

MAX_PRODUCTS = 5
MAX_RANGE_MODELS = 6  # distinct models listed for a price range, spread across the range
MAX_WORDS_SCANNED = 15  # a customer names the product near the start; this bounds the number of catalog lookups
MAX_WINDOW_WORDS = 4  # "galaxy s24 ultra 256gb" is about as long as a product name gets
# Everyday words that carry no product name; a search window never starts or ends with one ("máy không" would match
# every "Đen không gian"). Listed with and without accents because customers often type without.
STOP_WORDS = frozenset(
    "bạn ban có co bán ban không khong còn con hàng hang giá gia sỉ si lẻ le bao nhiêu nhieu cho hỏi hoi mình minh em anh chị chi "
    "của cua và va là la thì thi nào nao được duoc xin tôi toi muốn muon mua tìm tim cần can máy may điện dien thoại thoai "
    "ạ a ơi oi nhé nhe với voi".split()
)
NO_MATCH = (
    "Mình chưa thấy sản phẩm nào khớp với câu hỏi. "
    "Bạn thử gõ tên máy (ví dụ iPhone 15, Galaxy S24) hoặc liên hệ trực tiếp cửa hàng để được tư vấn."
)
BRAND_ALIASES = {"iphone": "Apple", "galaxy": "Samsung", "redmi": "Xiaomi", "poco": "Xiaomi"}


def _find_products(conn: sqlite3.Connection, message: str) -> list[Product]:
    """Longest window of consecutive words that matches a product, e.g. "iphone 15" in "iPhone 15 giá bao nhiêu?".

    Phones are preferred; other categories are only searched when no phone matches the window.
    """
    words = [w.strip("?!.,;:") for w in message.split()[:MAX_WORDS_SCANNED]]
    for size in range(min(MAX_WINDOW_WORDS, len(words)), 0, -1):
        for start in range(len(words) - size + 1):
            window_words = words[start : start + size]
            if window_words[0].lower() in STOP_WORDS or window_words[-1].lower() in STOP_WORDS:
                continue
            window = " ".join(window_words)
            if size == 1 and len(window) < 3:  # one or two letters match too many names by prefix
                continue
            found = search_products_by_text(conn, window, MAX_PRODUCTS, "phone") or search_products_by_text(
                conn, window, MAX_PRODUCTS
            )
            if found:
                return found
    return []


def _brand_in(conn: sqlite3.Connection, message: str) -> str | None:
    """The phone brand the customer named ("samsung", or "iphone" for Apple), if any."""
    words = set(normalize_text(message).split())
    for alias, brand in BRAND_ALIASES.items():
        if alias in words:
            return brand
    for (brand,) in conn.execute("SELECT DISTINCT brand FROM products WHERE category = 'phone'"):
        if normalize_text(brand) in words:
            return brand
    return None


def _spread(models: list[Product], count: int) -> list[Product]:
    """`count` models picked evenly across a list sorted by price, so a range shows cheap and dear ones alike."""
    if len(models) <= count:
        return models
    step = (len(models) - 1) / (count - 1)
    return [models[round(i * step)] for i in range(count)]


def _in_price_range(conn: sqlite3.Connection, message: str, low: int | None, high: int | None) -> tuple[str, list[Product]]:
    """In-stock phones within [low, high], one entry per model and storage size (colours collapsed)."""
    brand = _brand_in(conn, message)
    # model_construct skips the tool schema's cap of 20 rows: colours of the cheapest models would fill all 20.
    query = SearchProductsInput.model_construct(brand=brand, min_price=low, max_price=high, in_stock_only=True, limit=1000)
    rows = search_products(conn, query, category="phone")
    one_per_model: dict[tuple[str, str, int, int], Product] = {}
    for p in rows:  # rows come cheapest first
        one_per_model.setdefault((p.brand, p.model, p.ram_gb, p.rom_gb), p)
    label = f"tầm giá {describe_range(low, high)}" + (f" của {brand}" if brand else "")
    if not one_per_model:
        return f"Mình chưa thấy điện thoại nào còn hàng trong {label}. Bạn thử mở rộng khoảng giá hoặc đổi hãng nhé.", []
    shown = _spread(list(one_per_model.values()), MAX_RANGE_MODELS)
    lines = "\n".join(_describe(p, show_color=False) for p in shown)
    return f"Trong {label}, mình gợi ý các máy sau:\n{lines}", shown


def _money(amount: int) -> str:
    return f"{amount:,}".replace(",", ".") + "đ"


def _describe(p: Product, show_color: bool = True) -> str:
    spec = f" {p.ram_gb}GB/{p.rom_gb}GB" if p.rom_gb else ""
    color = f" {p.color}" if show_color else ""
    condition = "" if p.condition == "new" else " (máy cũ)"
    line = f"- {p.brand} {p.model}{spec}{color}{condition}: {_money(p.retail_price)}"
    return line + ("" if p.stock > 0 else " - tạm hết hàng")


def fallback_reply(conn: sqlite3.Connection, message: str) -> tuple[str, list[Product]]:
    if is_greeting(message):
        return greeting_reply(), []
    price_range = parse_price_range(message)
    if price_range:
        return _in_price_range(conn, message, *price_range)
    products = _find_products(conn, message)
    if not products:
        return NO_MATCH, []
    lines = "\n".join(_describe(p) for p in products)
    return f"Dưới đây là các sản phẩm phù hợp với câu hỏi của bạn:\n{lines}", products
