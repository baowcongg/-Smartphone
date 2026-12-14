"""Product search + detail. Pure business logic, no AI.

Numeric/enum filters run in parameterised SQL. Brand/model are matched in Python because SQLite has
no accent-insensitive compare; fine for a catalog of up to a few thousand rows.
"""
import re
import sqlite3
import unicodedata

from app.schemas.product import BrandModels, Product, SearchProductsInput

_WORD_SPLIT = re.compile(r"[^a-z0-9+]+")


def normalize_text(text: str) -> str:
    """Lowercase and strip Vietnamese diacritics so 'Điện' and 'dien' compare equal."""
    decomposed = unicodedata.normalize("NFD", text)
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    return stripped.replace("đ", "d").replace("Đ", "d").lower().strip()


def _words_of(text: str) -> list[str]:
    return [w for w in _WORD_SPLIT.split(normalize_text(text)) if w]


def _matches_all_words(query: str, target: str) -> bool:
    """Every query word must equal a whole word of the target ('15' must not match '150')."""
    target_words = set(_words_of(target))
    return all(w in target_words for w in _words_of(query))


def search_products(
    conn: sqlite3.Connection, query: SearchProductsInput, featured_only: bool = False, category: str | None = "phone"
) -> list[Product]:
    """Results: exact model match first, then cheapest retail price. featured_only limits to homepage products.

    category defaults to phones so the chatbot never offers a laptop as a phone; None searches every category.
    """
    where: list[str] = []
    params: dict[str, object] = {}
    for column, op, field in (
        ("retail_price", ">=", "min_price"),
        ("retail_price", "<=", "max_price"),
        ("ram_gb", "=", "ram_gb"),
        ("rom_gb", "=", "rom_gb"),
        ("condition", "=", "condition"),
    ):
        value = getattr(query, field)
        if value is not None:
            where.append(f"{column} {op} :{field}")
            params[field] = value
    if query.in_stock_only:
        where.append("stock > 0")
    if featured_only:
        where.append("featured = 1")
    if category:
        where.append("category = :category")
        params["category"] = category

    sql = "SELECT * FROM products"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY retail_price ASC, id ASC"
    products = [Product(**dict(r)) for r in conn.execute(sql, params).fetchall()]

    if query.brand:
        products = [p for p in products if _matches_all_words(query.brand, p.brand)]
    if query.model:
        products = [p for p in products if _matches_all_words(query.model, p.model)]
        wanted = normalize_text(query.model)
        products.sort(key=lambda p: normalize_text(p.model) != wanted)  # stable: keeps price order

    return products[: query.limit]


# A run of letters or a run of digits, each optionally followed by "+" ("Pro+", "S25+"). Splitting where letters
# meet digits makes "iphone15", "iPhone 15" and "iPhone15" all tokenize alike, and "Reno13" match "reno 13".
_SEARCH_TOKEN = re.compile(r"[a-z]+\+?|\d+\+?")

# Words typed around a product name that say nothing about which phone (the whole catalog is phones).
_FILLER_TOKENS = frozenset({"dien", "thoai", "dt", "may", "mau", "smartphone"})


_MIN_GLUED_QUERY_LENGTH = 4  # shorter would match inside almost any product text

def _search_tokens(text: str) -> list[str]:
    return _SEARCH_TOKEN.findall(normalize_text(text))


def _token_matches(query: str, target: str) -> bool:
    """Words match by prefix ("sam" finds "Samsung"). Numbers match whole ("15" finds "iPhone 15", never "A150")."""
    if query[0].isdigit():
        return target == query or target == query + "+"  # "s25" still finds "S25+"
    return target.startswith(query)


def _matches_all_tokens(
    query_tokens: list[str], name_tokens: list[str], spec_tokens: list[str], model_numbers: set[str], size_numbers: set[str]
) -> bool:
    """Every query token must match a token of the product.

    A model number ("12" in "iPhone 12") is looked up in the name only and a size ("12gb") in the specs only, so
    "iphone 12" does not also pull in phones with 12GB RAM or 128GB storage. Other tokens match either.
    """
    for q in query_tokens:
        if q in size_numbers:
            pool = spec_tokens
        elif q in model_numbers:
            pool = name_tokens
        else:
            pool = name_tokens + spec_tokens
        if not any(_token_matches(q, t) for t in pool):
            return False
    return True


def search_products_by_text(
    conn: sqlite3.Connection, text: str, limit: int, category: str | None = None
) -> list[Product]:
    """Free-text search for the storefront search box over brand, model, colour, RAM/ROM and condition.

    Accent-insensitive and forgiving about spacing ("iphone15"); filler words such as "điện thoại" are
    ignored, so a query made only of them lists every phone. `category` restricts the results to one category. In-stock phones first, then cheapest. Kept apart
    from search_products because that input doubles as the chatbot tool schema.
    """
    all_tokens = _search_tokens(text)
    if not all_tokens:  # punctuation only
        return []
    query_tokens = [t for t in all_tokens if t not in _FILLER_TOKENS]
    where = " WHERE category = ?" if category else ""
    rows = conn.execute(
        f"SELECT * FROM products{where} ORDER BY (stock > 0) DESC, retail_price ASC, id ASC", (category,) if category else ()
    ).fetchall()
    candidates: list[tuple[Product, list[str], list[str]]] = []
    for r in rows:
        p = Product(**dict(r))
        condition = "moi" if p.condition == "new" else "cu da qua su dung"
        name_tokens = _search_tokens(f"{p.brand} {p.model} {p.color}")
        spec_tokens = _search_tokens(f"{p.ram_gb}gb {p.rom_gb}gb {p.rom_gb} {condition}")
        candidates.append((p, name_tokens, spec_tokens))
    catalog_numbers = {t for _, name, _ in candidates for t in name if t[0].isdigit()}
    # A number followed by "gb" is a size even if some phone is called "iPhone 12"; a bare one is the model.
    size_numbers = {q for i, q in enumerate(query_tokens) if q[0].isdigit() and query_tokens[i + 1 : i + 2] == ["gb"]}
    model_numbers = {q for q in query_tokens if q in catalog_numbers} - size_numbers
    matched = [p for p, name, spec in candidates if _matches_all_tokens(query_tokens, name, spec, model_numbers, size_numbers)]
    # Nothing matched word by word: the name may have been split oddly ("sam sung", "i phone 15"), so look
    # for the query glued together inside the glued product text. Only a fallback: it is looser than the above.
    needle = "".join(query_tokens)
    if not matched and len(needle) >= _MIN_GLUED_QUERY_LENGTH:
        matched = [p for p, name, spec in candidates if needle in "".join(name + spec)]
    # In stock first, then the closest name: "iphone 15" names the phone exactly, while "Kính cường lực iPhone 15"
    # carries three extra words. Without this, cheap accessories always topped phone searches. The sort is stable,
    # so ties keep cheapest-first order.
    wanted = set(query_tokens)
    matched.sort(key=lambda p: (p.stock <= 0, sum(1 for t in _search_tokens(p.model) if t not in wanted)))
    return matched[:limit]


def _natural_key(text: str) -> list[int | str]:
    """'iPhone 9' sorts before 'iPhone 15': digit runs compare as numbers, the rest case-insensitively."""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", text)]


def list_brand_models(conn: sqlite3.Connection) -> list[BrandModels]:
    """Every phone model grouped by brand (all rows, featured or not), for the "Điện thoại" menu.

    Colours and storage sizes collapse into one entry per model. Brands with more models come first.
    """
    rows = conn.execute("SELECT DISTINCT brand, model FROM products WHERE category = 'phone'").fetchall()
    by_brand: dict[str, list[str]] = {}
    for r in rows:
        by_brand.setdefault(r["brand"], []).append(r["model"])
    groups = [BrandModels(brand=b, models=sorted(models, key=_natural_key)) for b, models in by_brand.items()]
    return sorted(groups, key=lambda g: (-len(g.models), g.brand.lower()))


def get_product_detail(conn: sqlite3.Connection, product_id: int) -> Product | None:
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        return None
    return Product(**dict(row))
