"""The catalog-only answer used when the AI advisor is unreachable."""
from app.services.chat_fallback_reply import NO_MATCH, fallback_reply


def test_names_the_phone_asked_about_with_its_price_only(conn):
    reply, products = fallback_reply(conn, "iPhone 15 giá bao nhiêu?")
    assert products and all(p.category == "phone" for p in products)
    assert all("iPhone 15" in p.model for p in products)
    assert "20.000.000đ" in reply and "sỉ" not in reply


def test_everyday_words_alone_do_not_match_products(conn):
    reply, products = fallback_reply(conn, "bạn có bán xe máy không")
    assert products == []
    assert reply == NO_MATCH


def test_falls_back_to_other_categories_when_no_phone_matches(conn):
    conn.execute(
        "INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url, category) "
        "VALUES ('Apple', 'MacBook Air M2', 8, 256, 'Xám', 'new', 22000000, 5, '/phones/placeholder.svg', 'laptop')"
    )
    _, products = fallback_reply(conn, "MacBook Air M2")
    assert products and all(p.category == "laptop" for p in products)


def test_price_range_lists_only_phones_inside_it(conn):
    reply, products = fallback_reply(conn, "tư vấn cho tôi tầm giá từ 15 đến 20 triệu")
    assert products
    assert all(15_000_000 <= p.retail_price <= 20_000_000 for p in products)
    assert "từ 15 đến 20 triệu" in reply


def test_price_range_keeps_the_brand_the_customer_named(conn):
    _, products = fallback_reply(conn, "samsung từ 10 đến 25 triệu")
    assert products and {p.brand for p in products} == {"Samsung"}


def test_empty_price_range_says_so(conn):
    reply, products = fallback_reply(conn, "dưới 1 triệu")
    assert products == []
    assert "chưa thấy điện thoại nào" in reply


def test_greeting_asks_how_to_help_in_varied_wording(conn):
    from app.services.chat_fallback_greeting import REPLIES

    for greeting in ("xin chào", "Chào shop ơi", "hello", "hi bạn"):
        reply, products = fallback_reply(conn, greeting)
        assert reply in REPLIES and products == []


def test_greeting_followed_by_a_question_is_not_just_a_greeting(conn):
    reply, products = fallback_reply(conn, "chào shop, iPhone 15 giá bao nhiêu")
    assert products and all("iPhone 15" in p.model for p in products)
