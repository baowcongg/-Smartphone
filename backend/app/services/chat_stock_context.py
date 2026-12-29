"""Live prices and stock for the products a customer names, looked up before the model is called.

The model is told to use its search tool for prices but sometimes skips it, then guesses a price or says a product is
sold out. Putting the matching database rows in the prompt means the right numbers are there either way.
"""
import re
import sqlite3

from app.repositories.product_repository import normalize_text, search_products, search_products_by_text
from app.schemas.product import Product, SearchProductsInput
from app.services.chat_fallback_price_range import parse_price_range
from app.services.chat_fallback_reply import BRAND_ALIASES, MAX_WINDOW_WORDS, STOP_WORDS

MAX_WORDS = 40  # bounds the number of catalog lookups per message
MAX_NAMES = 3  # products compared in one question ("iPhone 15 hay Galaxy S24")
ROWS_PER_NAME = 40  # colour rows; they collapse into far fewer lines
MAX_LINES = 12
MAX_CARDS = 8
HISTORY_TURNS = 2  # how many earlier customer messages a follow-up ("còn màu nào khác?") may refer to

_ABBREVIATIONS = (
    (re.compile(r"\bip\s?(?=\d)", re.I), "iPhone "),
    (re.compile(r"\bss\b", re.I), "Samsung"),
    (re.compile(r"(?<![a-z])(?:prm|promax)\b", re.I), " Pro Max"),
)
# Checked in order on accent-stripped text; without a match a price question is about phones.
_CATEGORY_WORDS = (
    ("accessory", re.compile(r"\b(?:op lung|cuong luc|sac|cap|the nho|phu kien|gia do)\b")),
    ("audio", re.compile(r"\b(?:tai nghe|loa|mic|micro|airpods)\b")),
    ("tablet", re.compile(r"\b(?:tablet|may tinh bang|ipad)\b")),
    ("laptop", re.compile(r"\b(?:laptop|macbook|may tinh)\b")),
)
_HEADER = (
    "DỮ LIỆU KHO HIỆN TẠI (vừa tra từ kho theo câu hỏi, có giá trị như kết quả tool; giá và tồn kho ở đây là đúng). "
    "Bỏ qua dòng không liên quan. Danh sách có thể chưa đủ: sản phẩm không có ở đây thì phải dùng tool search_products "
    "để tìm trước khi nói là không có hoặc hết hàng.\n\n"
)


def _words(text: str) -> list[str]:
    return [w for w in (raw.strip("?!.,;:()\"'").lower() for raw in text.split()) if w]


def _vocabulary(texts: list[str]) -> set[str]:
    """Every word with its accents and without. A customer's accents then count: "thế" is not read as "thẻ" (nhớ)."""
    words = {w for text in texts for w in _words(text)}
    return words | {normalize_text(w) for w in words}


def _named_products(conn: sqlite3.Connection, message: str) -> list[list[Product]]:
    """Matches of each product named in the message: the longest runs of words, not overlapping, up to MAX_NAMES."""
    names = conn.execute("SELECT DISTINCT brand, model FROM products").fetchall()
    any_name_word = _vocabulary([f"{r['brand']} {r['model']}" for r in names])
    # One word on its own must be a brand or the start of a model name: "nhanh" alone is not a "Củ sạc nhanh".
    leading_word = _vocabulary([r["brand"] for r in names] + [r["model"].split()[0] for r in names])
    words = _words(message)[:MAX_WORDS]
    used = [False] * len(words)
    found: list[list[Product]] = []
    for size in range(min(MAX_WINDOW_WORDS + 1, len(words)), 0, -1):
        for start in range(len(words) - size + 1):
            window = words[start : start + size]
            if any(used[start : start + size]) or window[0] in STOP_WORDS or window[-1] in STOP_WORDS:
                continue
            if size == 1 and (len(window[0]) < 3 or window[0] not in leading_word):
                continue
            # "s24" and "iphone15" are not words of any name as typed, so a digit also qualifies.
            if not any(w in any_name_word or any(c.isdigit() for c in w) for w in window):
                continue
            rows = search_products_by_text(conn, " ".join(window), ROWS_PER_NAME)
            if not rows:
                continue
            found.append(rows)
            used[start : start + size] = [True] * size
            if len(found) == MAX_NAMES:
                return found
    return found


def _brand_in(conn: sqlite3.Connection, text: str) -> str | None:
    words = set(text.split())
    for alias, brand in BRAND_ALIASES.items():
        if alias in words:
            return brand
    for (brand,) in conn.execute("SELECT DISTINCT brand FROM products"):
        if normalize_text(brand) in words:
            return brand
    return None


def _products_in_budget(conn: sqlite3.Connection, message: str) -> list[Product]:
    price_range = parse_price_range(message)
    if price_range is None:
        return []
    text = normalize_text(message)
    category = next((name for name, pattern in _CATEGORY_WORDS if pattern.search(text)), "phone")
    # model_construct skips the tool schema's cap of 20 rows, which colours of one model would use up.
    query = SearchProductsInput.model_construct(
        brand=_brand_in(conn, text), min_price=price_range[0], max_price=price_range[1], in_stock_only=True, limit=1000
    )
    return search_products(conn, query, category=category)


def _money(amount: int) -> str:
    return f"{amount:,}".replace(",", ".") + "đ"


def _groups(products: list[Product]) -> list[list[Product]]:
    """Colours of the same model, size, condition and price together."""
    groups: dict[tuple, list[Product]] = {}
    for p in products:
        groups.setdefault((p.brand, p.model, p.ram_gb, p.rom_gb, p.condition, p.retail_price), []).append(p)
    return list(groups.values())


def _line(colors: list[Product]) -> str:
    p = colors[0]
    spec = f" {p.ram_gb}GB/{p.rom_gb}GB" if p.rom_gb else ""
    used = "" if p.condition == "new" else " (máy cũ)"
    listed = ", ".join(f"{c.color} ({f'còn {c.stock}' if c.stock > 0 else 'hết hàng'})" for c in colors)
    return f"- {p.brand} {p.model}{spec}{used}: {_money(p.retail_price)}; màu: {listed}"


def _spread(groups: list[list[Product]], count: int) -> list[list[Product]]:
    """`count` groups picked evenly from a list sorted by price, so a budget question sees its whole range."""
    if len(groups) <= count:
        return groups
    step = (len(groups) - 1) / (count - 1)
    return [groups[round(i * step)] for i in range(count)]


def _expand(message: str) -> str:
    for pattern, full in _ABBREVIATIONS:
        message = pattern.sub(full, message)
    return message


def find_stock(conn: sqlite3.Connection, message: str, history: list[dict[str, str]]) -> list[list[Product]]:
    """Products the customer is asking about, grouped by colour; empty when no product or budget is recognised."""
    earlier = [turn["content"] for turn in reversed(history) if turn["role"] == "user"][:HISTORY_TURNS]
    for text in (_expand(m) for m in [message, *earlier]):
        groups = _spread(_groups(_products_in_budget(conn, text)), MAX_LINES)
        if not groups:
            # An equal share each, so the first product's sizes never push out the one it is compared with.
            named = _named_products(conn, text)
            groups = [g for rows in named for g in _groups(rows)[: MAX_LINES // len(named)]]
        if groups:
            return groups
    return []


def format_stock(groups: list[list[Product]]) -> str:
    """Prompt section with current prices and stock."""
    return _HEADER + "\n".join(dict.fromkeys(_line(g) for g in groups)) if groups else ""


def quoted_products(groups: list[list[Product]], reply: str) -> list[Product]:
    """Cards for the products the reply actually quotes (name and price), one per model and size.

    Needed because a model that already has the prices rarely calls the search tool, which used to supply the cards.
    """
    text = reply.lower()
    quoted = [g[0] for g in groups if g[0].model.lower() in text and _money(g[0].retail_price)[:-1] in text]
    return list({p.id: p for p in quoted}.values())[:MAX_CARDS]
