"""Sanity checks on the sample catalog so a typo in the seed data cannot ship a broken product."""
from collections import Counter
from pathlib import Path

from app.db.seed import seed_products
from app.db.seed_data import SEARCH_ONLY_PHONES, SEED_PHONES, STOREFRONT_PHONES
from app.schemas.product import MAX_SEARCH_LIMIT

FRONTEND_PUBLIC = Path(__file__).resolve().parents[2] / "frontend" / "public"


def test_no_duplicate_configuration_and_colour():
    keys = Counter((p.brand, p.model, p.rom_gb, p.color) for p in SEED_PHONES)
    assert [k for k, n in keys.items() if n > 1] == []


def test_every_row_is_well_formed():
    for p in SEED_PHONES:
        label = f"{p.brand} {p.model} {p.color}"
        assert p.condition in ("new", "used"), label
        if p.category in ("phone", "tablet", "laptop"):
            assert p.ram_gb > 0 and p.rom_gb > 0, label
        else:  # audio and accessories have no RAM/storage
            assert p.ram_gb == 0 and p.rom_gb == 0, label
        assert p.retail_price > 0 and p.retail_price % 10_000 == 0, label
        assert p.stock >= 0, label
        assert p.color.strip() == p.color and p.color, label


def test_referenced_images_exist():
    missing = [p.image_url for p in SEED_PHONES if p.image_url and not (FRONTEND_PUBLIC / p.image_url.lstrip("/")).is_file()]
    assert missing == []


def test_storefront_rows_come_first_so_existing_product_ids_never_move():
    """Carts refer to products by id; inserting before the storefront rows would repoint them."""
    assert SEED_PHONES[: len(STOREFRONT_PHONES)] == STOREFRONT_PHONES
    assert all(p.featured for p in STOREFRONT_PHONES)
    # Search-only rows are hidden from the homepage unless a row opts in with featured=True; either way they
    # come after the storefront rows, so no id moves.


def test_a_brand_s_homepage_rows_fit_in_one_api_call():
    """Homepage sections load a brand with one request, so featured rows per brand must stay within the API cap."""
    per_brand = Counter(p.brand for p in SEED_PHONES if p.featured)
    assert max(per_brand.values()) <= MAX_SEARCH_LIMIT, per_brand


def test_seeding_stores_the_featured_flag(conn):
    seed_products(conn)
    total, featured = conn.execute("SELECT count(*), sum(featured) FROM products").fetchone()
    assert total == len(SEED_PHONES)
    assert featured == sum(p.featured for p in SEED_PHONES)
