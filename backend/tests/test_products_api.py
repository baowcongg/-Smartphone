import pytest
from fastapi.testclient import TestClient

from app.db.session import get_conn
from app.main import app
from app.schemas.product import MAX_LIST_LIMIT, SearchProductsInput


@pytest.fixture
def client(conn):
    """Shares the `conn` fixture so tests can change rows (e.g. featured) and then call the API."""

    def override():
        yield conn

    app.dependency_overrides[get_conn] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_search_returns_products_without_wholesale_tiers(client):
    res = client.get("/api/products", params={"brand": "Samsung", "max_price": 20_000_000})
    assert res.status_code == 200
    [phone] = res.json()["products"]
    assert phone["model"] == "Galaxy S24"
    assert "price_tiers" not in phone


def test_phone_models_groups_every_model_by_brand(client):
    res = client.get("/api/products/models")
    assert res.status_code == 200
    # Brands with more models first; models in natural order ("iPhone 12" before "iPhone 15").
    assert res.json()["brands"] == [
        {"brand": "Apple", "models": ["iPhone 12", "iPhone 15", "iPhone 15 Pro"]},
        {"brand": "Xiaomi", "models": ["Redmi 150", "Redmi Note 13"]},
        {"brand": "Samsung", "models": ["Galaxy S24"]},
    ]


def test_phone_models_collapses_colours_and_storage_and_includes_search_only_rows(client, conn):
    conn.execute(
        "INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url, featured) "
        "VALUES ('Apple', 'iPhone 15', 6, 256, 'Hồng', 'new', 24000000, 3, '/x.png', 0)"
    )
    conn.commit()
    apple = next(b for b in client.get("/api/products/models").json()["brands"] if b["brand"] == "Apple")
    assert apple["models"].count("iPhone 15") == 1


def test_phone_models_sorts_numbers_numerically(client, conn):
    conn.execute(
        "INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url) "
        "VALUES ('Apple', 'iPhone 9', 2, 64, 'Đen', 'used', 3000000, 1, '/x.png')"
    )
    conn.commit()
    apple = next(b for b in client.get("/api/products/models").json()["brands"] if b["brand"] == "Apple")
    assert apple["models"][:3] == ["iPhone 9", "iPhone 12", "iPhone 15"]


def test_product_detail_returns_product(client):
    [phone] = client.get("/api/products", params={"brand": "Samsung", "max_price": 20_000_000}).json()["products"]
    res = client.get(f"/api/products/{phone['id']}")
    assert res.status_code == 200
    assert res.json()["model"] == "Galaxy S24"
    assert "price_tiers" not in res.json()


def _search_models(client, q):
    res = client.get("/api/products/search", params={"q": q})
    assert res.status_code == 200
    return [p["model"] for p in res.json()["products"]]


def test_text_search_matches_word_prefixes_in_any_order(client):
    assert _search_models(client, "iph 15") == ["iPhone 15", "iPhone 15 Pro"]
    assert _search_models(client, "pro iphone") == ["iPhone 15 Pro"]


def test_text_search_is_accent_and_case_insensitive(client):
    assert _search_models(client, "SAMSUNG đen") == ["Galaxy S24"]


def test_text_search_does_not_match_inside_a_number(client):
    assert _search_models(client, "redmi 15") == ["Redmi 150"]
    assert "Redmi 150" not in _search_models(client, "redmi 13")


def test_model_number_is_not_matched_against_ram_or_storage(client, conn):
    # iPhone 15 has 128GB storage and the added Pro has 12GB RAM; neither is an "iPhone 12".
    conn.execute(
        "INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url) "
        "VALUES ('Apple', 'iPhone 17 Pro', 12, 512, 'Đen', 'new', 40000000, 5, '/phones/placeholder.svg')"
    )
    conn.commit()
    assert _search_models(client, "iphone 12") == ["iPhone 12"]
    assert _search_models(client, "iphone12") == ["iPhone 12"]


def test_plain_number_that_is_not_a_model_number_still_searches_storage_and_ram(client):
    assert _search_models(client, "iphone 128") == ["iPhone 15"]
    assert _search_models(client, "iphone 12gb") == []  # 12GB is a size, not the iPhone 12


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("iphone15", ["iPhone 15", "iPhone 15 Pro"]),  # letters and digits typed together
        ("iphone 15pro", ["iPhone 15 Pro"]),
        ("redmi note13", ["Redmi Note 13"]),
        ("IPHONE-15", ["iPhone 15", "iPhone 15 Pro"]),
        ("dien thoai samsung", ["Galaxy S24"]),  # filler words are ignored
        ("điện thoại samsung", ["Galaxy S24"]),
        ("màu đen samsung", ["Galaxy S24"]),
    ],
)
def test_text_search_is_forgiving_about_spacing_and_filler_words(client, typed, expected):
    assert _search_models(client, typed) == expected


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("sam sung", ["Galaxy S24"]),  # brand split in two: found by the glued-text fallback
        ("i phone 15", ["iPhone 15", "iPhone 15 Pro"]),
        ("red mi note 13", ["Redmi Note 13"]),
        ("nokia", []),
        ("xyz abc", []),
    ],
)
def test_text_search_falls_back_to_glued_text_when_words_do_not_match(client, typed, expected):
    assert _search_models(client, typed) == expected


def test_glued_fallback_is_not_used_when_word_matching_already_found_something(client):
    # The fallback is looser (substring of the glued text), so it must not widen a query that already has hits.
    assert _search_models(client, "iphone 15") == ["iPhone 15", "iPhone 15 Pro"]


def test_text_search_with_only_filler_words_lists_every_phone(client):
    assert len(_search_models(client, "điện thoại")) == 6


def test_text_search_with_only_punctuation_finds_nothing(client):
    assert _search_models(client, "()") == []


def test_text_search_keeps_the_plus_in_model_names(client, conn):
    conn.execute(
        "INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url) "
        "VALUES ('Realme', '12 Pro+', 12, 512, 'Nâu', 'new', 12000000, 5, '/x.png'), "
        "('Realme', '12 Pro', 8, 256, 'Nâu', 'new', 9000000, 5, '/x.png')"
    )
    conn.commit()
    assert _search_models(client, "realme 12 pro+") == ["12 Pro+"]
    assert sorted(_search_models(client, "realme 12 pro")) == ["12 Pro", "12 Pro+"]


def test_text_search_lists_in_stock_before_out_of_stock(client):
    assert _search_models(client, "apple")[-1] == "iPhone 12"


def test_text_search_without_match_or_blank_query(client):
    assert _search_models(client, "nokia") == []
    assert client.get("/api/products/search", params={"q": "   "}).status_code == 422
    assert client.get("/api/products/search").status_code == 422


def test_product_detail_unknown_id_is_404(client):
    assert client.get("/api/products/999999").status_code == 404


def test_featured_only_lists_just_homepage_products(client, conn):
    conn.execute("UPDATE products SET featured = 1 WHERE id = 1")
    conn.commit()
    params = {"in_stock_only": False, "limit": 20}
    everything = client.get("/api/products", params=params).json()["products"]
    featured = client.get("/api/products", params={**params, "featured_only": True}).json()["products"]
    assert len(everything) == 6
    assert [p["id"] for p in featured] == [1]


def test_text_search_also_finds_products_that_are_not_featured(client, conn):
    conn.execute("UPDATE products SET featured = 1 WHERE id = 1")  # iPhone 15 only
    conn.commit()
    res = client.get("/api/products/search", params={"q": "iphone 15 pro"})
    assert [p["model"] for p in res.json()["products"]] == ["iPhone 15 Pro"]  # id 2, not featured


def test_featured_only_is_not_part_of_the_chatbot_tool_schema():
    assert "featured_only" not in SearchProductsInput.model_json_schema()["properties"]


def test_rejects_limit_above_max_with_422(client):
    assert client.get("/api/products", params={"limit": MAX_LIST_LIMIT + 1}).status_code == 422
    assert client.get("/api/products", params={"limit": MAX_LIST_LIMIT}).status_code == 200
