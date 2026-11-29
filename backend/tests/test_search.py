import pytest
from pydantic import ValidationError

from app.schemas.product import SearchProductsInput
from app.repositories.product_repository import get_product_detail, normalize_text, search_products


def models(conn, **kwargs) -> list[str]:
    return [p.model for p in search_products(conn, SearchProductsInput(**kwargs))]


def test_filters_by_brand_case_insensitively(conn):
    assert models(conn, brand="apple") == ["iPhone 15", "iPhone 15 Pro"]  # iPhone 12 is out of stock


def test_excludes_out_of_stock_by_default(conn):
    assert "iPhone 12" not in models(conn, brand="Apple")
    assert "iPhone 12" in models(conn, brand="Apple", in_stock_only=False)


def test_filters_by_price_range_on_retail_price(conn):
    assert models(conn, min_price=18_000_000, max_price=21_000_000) == ["Galaxy S24", "iPhone 15"]


def test_filters_by_ram_and_rom(conn):
    assert models(conn, ram_gb=8, rom_gb=256) == ["Redmi Note 13", "Galaxy S24", "iPhone 15 Pro"]


def test_filters_by_condition(conn):
    assert models(conn, condition="used", in_stock_only=False) == ["iPhone 12"]


def test_model_matches_whole_words_only(conn):
    assert models(conn, model="Redmi 15") == []  # "15" must not match "150"
    assert models(conn, model="Redmi 150") == ["Redmi 150"]


def test_exact_model_ranks_first_then_cheaper(conn):
    assert models(conn, model="iPhone 15") == ["iPhone 15", "iPhone 15 Pro"]


def test_normalize_text_strips_vietnamese_diacritics():
    assert normalize_text("Điện Thoại") == "dien thoai"


def test_limit_and_price_order(conn):
    page = search_products(conn, SearchProductsInput(limit=2))
    assert len(page) == 2
    assert page[0].retail_price <= page[1].retail_price


def test_rejects_limit_above_max_and_unknown_fields():
    with pytest.raises(ValidationError):
        SearchProductsInput(limit=999)
    with pytest.raises(ValidationError):
        SearchProductsInput(color="red")


def test_sql_looking_text_is_plain_text(conn):
    assert models(conn, brand="Apple'; DROP TABLE products;--") == []
    assert models(conn, brand="Apple")  # table still intact


def test_get_product_detail(conn):
    assert get_product_detail(conn, 1).model == "iPhone 15"
    assert get_product_detail(conn, 9999) is None
