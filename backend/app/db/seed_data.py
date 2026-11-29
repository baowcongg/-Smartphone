"""Sample catalog for development. Replace with real data via CSV import later.

STOREFRONT_PHONES are the homepage showcase. SEARCH_ONLY_PHONES (seed_data_search_only.py) add depth for the
search box and the chatbot without crowding the homepage.
"""
from app.db.seed_data_audio_accessories import AUDIO_ACCESSORY_PRODUCTS
from app.db.seed_data_search_only import SEARCH_ONLY_PHONES
from app.db.seed_data_tablets_laptops import TABLET_LAPTOP_PRODUCTS
from app.db.seed_phone import SeedPhone

STOREFRONT_PHONES: list[SeedPhone] = [
    SeedPhone("Apple", "iPhone 15", 6, 128, "Xanh dương", "new", 21_990_000, 120, "/ads/iPhone15.png"),
    SeedPhone("Apple", "iPhone 15 Pro", 8, 256, "Titan đen", "new", 28_490_000, 45, "/ads/iPhone15Pro.png"),
    SeedPhone("Apple", "iPhone 15 Pro Max", 8, 256, "Titan trắng", "new", 32_990_000, 30, "/ads/iPhone15ProMaxTrang.png"),
    SeedPhone("Apple", "iPhone 14", 6, 128, "Tím", "new", 16_990_000, 60, "/ads/iPhone14.png"),
    SeedPhone("Apple", "iPhone 13", 4, 128, "Hồng", "used", 10_490_000, 25, "/ads/iPhone13Vuong.png"),
    SeedPhone("Apple", "iPhone 12", 4, 64, "Trắng", "used", 7_290_000, 18, "/ads/Iphone12.png"),
    SeedPhone("Apple", "iPhone 16", 8, 128, "Đen", "new", 24_990_000, 90, "/ads/iPhone16.png"),
    SeedPhone("Apple", "iPhone 16 Pro Max", 8, 512, "Titan sa mạc", "new", 38_990_000, 12, "/ads/iPhone16ProMaxSamac.png"),
    # Prices below follow cellphones.com.vn/mobile/apple.html (checked 2026-11-01); RAM, colour and stock are sample values.
    SeedPhone("Apple", "iPhone 18 Pro Max", 12, 1024, "Đỏ Burgundy", "new", 61_490_000, 70, "/ads/Iphone18ProMaxDo.png"),
    SeedPhone("Apple", "iPhone Air", 12, 256, "Trắng mây", "new", 23_390_000, 25, "/ads/iPhoneAir.png"),
    SeedPhone("Apple", "iPhone 17", 8, 256, "Tím oải hương", "new", 28_990_000, 60, "/ads/iPhone17.png"),
    SeedPhone("Apple", "iPhone 17 Pro", 12, 256, "Bạc", "new", 31_990_000, 40, "/ads/iPhone17ProBac.png"),
    SeedPhone("Apple", "iPhone 18 Pro Max", 12, 256, "Băng Thanh", "new", 41_990_000, 50, "/ads/Iphone18ProMaxXanh.png"),
    SeedPhone("Apple", "iPhone Duo", 12, 256, "Trắng ánh sao", "new", 64_990_000, 20, "/ads/iPhoneDuo.png"),
    SeedPhone("Apple", "iPhone 17 Pro Max", 12, 512, "Cam vũ trụ", "new", 41_390_000, 15, "/ads/iPhone17ProMaxCam.png"),
    SeedPhone("Samsung", "Galaxy S24", 8, 256, "Đen", "new", 19_490_000, 70, "/ads/GalaxyS24.png"),
    SeedPhone("Samsung", "Galaxy S24 Ultra", 12, 256, "Xám", "new", 28_990_000, 40, "/ads/GalaxyS24Ultra.png"),
    SeedPhone("Samsung", "Galaxy S23 FE", 8, 128, "Tím", "new", 11_490_000, 55, "/ads/GalaxyS23FE.png"),
    SeedPhone("Samsung", "Galaxy A55 5G", 8, 128, "Xanh nhạt", "new", 9_990_000, 150, "/ads/GalaxyA55.png"),
    SeedPhone("Samsung", "Galaxy A35 5G", 8, 128, "Xanh nhạt", "new", 8_190_000, 140, "/ads/GalaxyA35.png"),
    SeedPhone("Samsung", "Galaxy A15", 4, 128, "Đen", "new", 4_690_000, 200, "/ads/GalaxyA15.png"),
    SeedPhone("Samsung", "Galaxy Z Flip5", 8, 256, "Kem", "used", 13_990_000, 8, "/ads/GalaxyZFlip5.png"),
    SeedPhone("Xiaomi", "Redmi Note 13", 8, 256, "Đen", "new", 5_790_000, 220, "/ads/RedmiNote13.png"),
    SeedPhone("Xiaomi", "Redmi Note 13 Pro", 8, 256, "Xanh", "new", 7_490_000, 160, "/ads/RedmiNote13Pro.png"),
    SeedPhone("Xiaomi", "Redmi 13C", 4, 128, "Trắng", "new", 2_990_000, 300, "/ads/Redmi13C.png"),
    SeedPhone("Xiaomi", "Xiaomi 14", 12, 256, "Trắng", "new", 18_990_000, 25),
    SeedPhone("Xiaomi", "POCO X6 Pro", 12, 512, "Vàng", "new", 8_990_000, 75),
    SeedPhone("OPPO", "Reno11 F 5G", 8, 256, "Xanh", "new", 8_490_000, 110),
    SeedPhone("OPPO", "Reno11", 8, 256, "Xám", "new", 10_990_000, 65),
    SeedPhone("OPPO", "A79 5G", 8, 256, "Tím", "new", 6_990_000, 130, "/ads/OppoA79.png"),
    SeedPhone("OPPO", "A18", 4, 64, "Xanh dương", "new", 2_990_000, 250, "/ads/OppoA18.png"),
    SeedPhone("OPPO", "Find X7 Ultra", 16, 512, "Nâu", "new", 24_990_000, 6),
    SeedPhone("Realme", "C67", 8, 256, "Xanh lá", "new", 4_990_000, 90, "/ads/RealmeC67.png"),
    SeedPhone("Realme", "12 Pro+", 12, 512, "Nâu", "new", 12_990_000, 35),
    SeedPhone("Vivo", "Y36", 8, 128, "Đen", "new", 5_290_000, 100, "/ads/VivoY36.png"),
    SeedPhone("Vivo", "V30e", 8, 256, "Xanh", "new", 8_990_000, 0),
]

# Storefront rows come first: products get ids in list order and carts hold ids, so the order must not change.
SEED_PHONES: list[SeedPhone] = [*STOREFRONT_PHONES, *SEARCH_ONLY_PHONES, *TABLET_LAPTOP_PRODUCTS, *AUDIO_ACCESSORY_PRODUCTS]
