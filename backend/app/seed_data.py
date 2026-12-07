"""Sample catalog for development. Replace with real data via CSV import later."""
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


SEED_PHONES: list[SeedPhone] = [
    SeedPhone("Apple", "iPhone 15", 6, 128, "Đen", "new", 21_990_000, 120),
    SeedPhone("Apple", "iPhone 15", 6, 256, "Xanh", "new", 22_990_000, 80),
    SeedPhone("Apple", "iPhone 15 Pro", 8, 256, "Titan tự nhiên", "new", 28_490_000, 45),
    SeedPhone("Apple", "iPhone 15 Pro Max", 8, 256, "Titan xanh", "new", 32_990_000, 30),
    SeedPhone("Apple", "iPhone 14", 6, 128, "Tím", "new", 16_990_000, 60),
    SeedPhone("Apple", "iPhone 13", 4, 128, "Hồng", "used", 10_490_000, 25),
    SeedPhone("Apple", "iPhone 12", 4, 64, "Trắng", "used", 7_290_000, 18),
    SeedPhone("Apple", "iPhone 16", 8, 128, "Đen", "new", 24_990_000, 90),
    SeedPhone("Apple", "iPhone 16 Pro Max", 8, 512, "Titan sa mạc", "new", 38_990_000, 12),
    # Prices below follow cellphones.com.vn/mobile/apple.html (checked 2026-11-01); RAM, colour and stock are sample values.
    SeedPhone("Apple", "iPhone 18 Pro Max", 8, 512, "Đen", "new", 14_290_000, 70),
    SeedPhone("Apple", "iPhone Air", 12, 256, "Đen", "new", 23_390_000, 25),
    SeedPhone("Apple", "iPhone 17", 8, 256, "Xanh", "new", 28_990_000, 60),
    SeedPhone("Apple", "iPhone 17 Pro", 12, 256, "Cam vũ trụ", "new", 31_990_000, 40),
    SeedPhone("Apple", "iPhone 17 Pro Max", 12, 256, "Xanh đậm", "new", 34_990_000, 35),
    SeedPhone("Apple", "iPhone 17 Pro", 12, 512, "Bạc", "new", 38_490_000, 20),
    SeedPhone("Apple", "iPhone 17 Pro Max", 12, 512, "Cam vũ trụ", "new", 41_390_000, 15),
    SeedPhone("Samsung", "Galaxy S24", 8, 256, "Đen", "new", 19_490_000, 70),
    SeedPhone("Samsung", "Galaxy S24 Ultra", 12, 256, "Xám titan", "new", 28_990_000, 40),
    SeedPhone("Samsung", "Galaxy S23 FE", 8, 128, "Xanh mint", "new", 11_490_000, 55),
    SeedPhone("Samsung", "Galaxy A55 5G", 8, 128, "Xanh", "new", 9_990_000, 150),
    SeedPhone("Samsung", "Galaxy A35 5G", 8, 128, "Tím", "new", 8_190_000, 140),
    SeedPhone("Samsung", "Galaxy A15", 4, 128, "Đen", "new", 4_690_000, 200),
    SeedPhone("Samsung", "Galaxy Z Flip5", 8, 256, "Tím", "used", 13_990_000, 8),
    SeedPhone("Xiaomi", "Redmi Note 13", 8, 256, "Đen", "new", 5_790_000, 220),
    SeedPhone("Xiaomi", "Redmi Note 13 Pro", 8, 256, "Xanh", "new", 7_490_000, 160),
    SeedPhone("Xiaomi", "Redmi 13C", 4, 128, "Trắng", "new", 2_990_000, 300, "/ads/Redmi13C.png"),
    SeedPhone("Xiaomi", "Xiaomi 14", 12, 256, "Trắng", "new", 18_990_000, 25),
    SeedPhone("Xiaomi", "POCO X6 Pro", 12, 512, "Vàng", "new", 8_990_000, 75),
    SeedPhone("OPPO", "Reno11 F 5G", 8, 256, "Xanh", "new", 8_490_000, 110),
    SeedPhone("OPPO", "Reno11", 8, 256, "Xám", "new", 10_990_000, 65),
    SeedPhone("OPPO", "A79 5G", 8, 256, "Tím", "new", 6_990_000, 130),
    SeedPhone("OPPO", "A18", 4, 64, "Xanh dương", "new", 2_990_000, 250, "/ads/OppoA18.png"),
    SeedPhone("OPPO", "Find X7 Ultra", 16, 512, "Nâu", "new", 24_990_000, 6),
    SeedPhone("Realme", "C67", 8, 256, "Xanh lá", "new", 4_990_000, 90),
    SeedPhone("Realme", "12 Pro+", 12, 512, "Nâu", "new", 12_990_000, 35),
    SeedPhone("Vivo", "Y36", 8, 128, "Vàng", "new", 5_290_000, 100),
    SeedPhone("Vivo", "V30e", 8, 256, "Xanh", "new", 8_990_000, 0),
]

# Wholesale discount per tier: 1+ = -3%, 10+ = -6%, 50+ = -9% off retail.
TIER_DISCOUNTS: list[tuple[int, float]] = [(1, 0.03), (10, 0.06), (50, 0.09)]


def build_price_tiers(retail_price: int) -> list[tuple[int, int]]:
    """Return [(min_qty, unit_price)], unit price rounded to the nearest 10k VND."""
    return [
        (min_qty, round(retail_price * (1 - discount) / 10_000) * 10_000)
        for min_qty, discount in TIER_DISCOUNTS
    ]
