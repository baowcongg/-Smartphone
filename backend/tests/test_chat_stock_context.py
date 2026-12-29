"""Live prices and stock reach the prompt without the model having to call a tool."""
import pytest

from app.services.chat_stock_context import find_stock, format_stock, quoted_products
from app.services.chat_tool_executor import execute_tool


def stock_context(conn, message, history):
    return format_stock(find_stock(conn, message, history))


@pytest.fixture
def shop(conn):
    for brand, model, color, price, stock, category in (
        ("Rode", "Wireless GO II", "Đen", 6_190_000, 12, "audio"),
        ("Apple", "AirPods Pro 2 USB-C", "Trắng", 5_690_000, 20, "audio"),
        ("Cường lực", "Kính cường lực iPhone 15", "Trong suốt", 120_000, 300, "accessory"),
        ("Samsung", "Củ sạc nhanh 25W", "Trắng", 390_000, 50, "accessory"),
        ("Apple", "iPhone 17 Pro Max", "Cam", 37_990_000, 9, "phone"),
        ("SanDisk", "Thẻ nhớ microSD", "Đen", 250_000, 50, "accessory"),
    ):
        conn.execute(
            "INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url, category) "
            "VALUES (?, ?, 0, 0, ?, 'new', ?, ?, '/x.png', ?)", (brand, model, color, price, stock, category),
        )
    return conn


@pytest.mark.parametrize(("question", "expected"), [
    ("Mic Rode Wireless GO II giá bao nhiêu?", "Rode Wireless GO II: 6.190.000đ; màu: Đen (còn 12)"),
    ("Tai nghe AirPods Pro 2 USB-C giá bao nhiêu?", "5.690.000đ"),
    ("Kính cường lực iPhone 15 giá bao nhiêu?", "120.000đ"),
    ("ip15 giá sao shop", "Apple iPhone 15 6GB/128GB: 20.000.000đ"),
    ("iphone 12 còn không", "hết hàng"),
    ("ip17prm giá", "iPhone 17 Pro Max"),
])
def test_named_product_is_quoted_from_the_database(shop, question, expected):
    assert expected in stock_context(shop, question, [])


def test_two_products_in_one_question_are_both_listed(shop):
    text = stock_context(shop, "So sánh iPhone 15 và Galaxy S24 giúp mình", [])
    assert "iPhone 15 6GB" in text and "Galaxy S24" in text


def test_budget_question_lists_the_brand_within_range(shop):
    text = stock_context(shop, "Tư vấn điện thoại Xiaomi tầm 6 triệu", [])
    assert "Redmi Note 13" in text and "Redmi 150" not in text and "AirPods" not in text


def test_budget_question_about_another_category_does_not_list_phones(shop):
    text = stock_context(shop, "tai nghe tầm 6 triệu", [])
    assert "AirPods" in text and "Redmi" not in text


def test_follow_up_uses_the_previous_question(shop):
    history = [{"role": "user", "content": "iPhone 15 giá bao nhiêu"}, {"role": "assistant", "content": "20.000.000đ"}]
    assert "iPhone 15" in stock_context(shop, "còn màu nào khác không?", history)


@pytest.mark.parametrize("message", ["xin chào", "giao hàng nhanh không?", "bảo hành thế nào", "có màu đen không", "?!"])
def test_messages_without_a_product_add_nothing(shop, message):
    assert stock_context(shop, message, []) == ""


def test_tool_search_without_category_also_finds_other_categories(shop):
    _, products = execute_tool(shop, "search_products", {"model": "AirPods Pro 2"})
    assert [p.model for p in products] == ["AirPods Pro 2 USB-C"]
    _, phones_only = execute_tool(shop, "search_products", {"model": "AirPods Pro 2", "category": "phone"})
    assert phones_only == []


def test_cards_are_only_the_products_quoted_with_their_price(shop):
    groups = find_stock(shop, "iphone 15", [])
    assert len(groups) > 1  # the Pro and the screen protector match the words too
    cards = quoted_products(groups, "**iPhone 15** 128GB giá **20.000.000đ**, còn hàng.")
    assert [(p.model, p.retail_price) for p in cards] == [("iPhone 15", 20_000_000)]
    assert quoted_products(groups, "Bạn cần tư vấn gì thêm không?") == []
