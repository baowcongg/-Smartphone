"""Sample audio gear and accessories. They have no RAM/storage, so both are stored as 0; no product images yet."""
from app.db.seed_phone import SeedPhone
from app.db.seed_product_image import generated_image_url


def _audio(brand: str, model: str, color: str, price: int, stock: int) -> SeedPhone:
    return SeedPhone(brand, model, 0, 0, color, "new", price, stock, generated_image_url(brand, model), featured=False, category="audio")


def _accessory(brand: str, model: str, color: str, price: int, stock: int) -> SeedPhone:
    return SeedPhone(brand, model, 0, 0, color, "new", price, stock, generated_image_url(brand, model), featured=False, category="accessory")


AUDIO_ACCESSORY_PRODUCTS: list[SeedPhone] = [
    _audio("Apple", "AirPods Pro 2 USB-C", "Trắng", 5_690_000, 60),
    _audio("Apple", "AirPods 4", "Trắng", 3_490_000, 80),
    _audio("Samsung", "Galaxy Buds3 Pro", "Bạc", 4_990_000, 45),
    _audio("Sony", "WH-1000XM5", "Đen", 7_490_000, 20),
    _audio("Sony", "WF-C700N", "Đen", 2_290_000, 50),
    _audio("JBL", "Flip 6", "Xanh", 2_490_000, 40),
    _audio("JBL", "Tune 520BT", "Đen", 990_000, 90),
    _audio("Marshall", "Emberton II", "Đen", 4_290_000, 18),
    _audio("Anker", "Soundcore Q30", "Đen", 1_890_000, 35),
    _audio("Hollyland", "Lark M2 Mic không dây", "Đen", 3_290_000, 25),
    _audio("Rode", "Wireless GO II", "Đen", 6_190_000, 12),
    _audio("Boya", "BY-M1 Mic cài áo", "Đen", 290_000, 150),
    _accessory("Apple", "Củ sạc nhanh 20W USB-C", "Trắng", 490_000, 200),
    _accessory("Apple", "Apple Watch SE 2 40mm", "Đen", 5_990_000, 30),
    _accessory("Anker", "Pin dự phòng 20000mAh 22.5W", "Đen", 890_000, 70),
    _accessory("Anker", "Cáp USB-C to USB-C 1.8m", "Đen", 190_000, 250),
    _accessory("Baseus", "Cáp sạc nhanh 100W 2m", "Đen", 250_000, 180),
    _accessory("Samsung", "Củ sạc nhanh 25W", "Đen", 390_000, 160),
    _accessory("SanDisk", "Thẻ nhớ microSD 128GB", "Đỏ", 290_000, 120),
    _accessory("Spigen", "Ốp lưng iPhone 15 Pro", "Đen", 450_000, 90),
    _accessory("Cường lực", "Kính cường lực iPhone 15", "Trong suốt", 120_000, 300),
    _accessory("UGREEN", "Giá đỡ điện thoại để bàn", "Đen", 180_000, 110),
]
