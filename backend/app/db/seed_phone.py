"""Row shape of the sample catalog, shared by the storefront and search-only catalog modules."""
from typing import NamedTuple


class SeedPhone(NamedTuple):
    brand: str
    model: str
    ram_gb: int
    rom_gb: int
    color: str
    condition: str  # "new" | "used"
    retail_price: int  # VND
    stock: int
    image_url: str = ""  # empty -> placeholder image
    featured: bool = True  # False: searchable but not listed in the homepage sections
    category: str = "phone"  # "phone" | "tablet" | "laptop" | "audio" | "accessory"


def search_only_colorways(
    brand: str, model: str, ram_gb: int, rom_gb: int, retail_price: int,
    colors: list[tuple[str, int] | tuple[str, int, str]], condition: str = "new",
) -> list[SeedPhone]:
    """One search-only row per colour of the same configuration.

    `colors` is [(colour, stock)] or [(colour, stock, image_url)]; without an image the row uses the placeholder.
    """
    return [
        SeedPhone(brand, model, ram_gb, rom_gb, c[0], condition, retail_price, c[1], c[2] if len(c) > 2 else "", featured=False)
        for c in colors
    ]
