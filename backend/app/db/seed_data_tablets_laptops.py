"""Sample tablets and laptops. RAM, storage, colour, price and stock are sample values (no product images yet)."""
from app.db.seed_phone import SeedPhone
from app.db.seed_product_image import generated_image_url


def _tablet(brand: str, model: str, ram: int, rom: int, color: str, price: int, stock: int, condition: str = "new") -> SeedPhone:
    return SeedPhone(brand, model, ram, rom, color, condition, price, stock, generated_image_url(brand, model), featured=False, category="tablet")


def _laptop(brand: str, model: str, ram: int, rom: int, color: str, price: int, stock: int, condition: str = "new") -> SeedPhone:
    return SeedPhone(brand, model, ram, rom, color, condition, price, stock, generated_image_url(brand, model), featured=False, category="laptop")


TABLET_LAPTOP_PRODUCTS: list[SeedPhone] = [
    _tablet("Apple", "iPad 10 WiFi", 4, 64, "Xanh", 9_990_000, 40),
    _tablet("Apple", "iPad Air M2 11 inch", 8, 128, "Xám", 16_990_000, 25),
    _tablet("Apple", "iPad Pro M4 11 inch", 8, 256, "Đen", 28_990_000, 12),
    _tablet("Samsung", "Galaxy Tab S9 FE", 6, 128, "Xám", 9_490_000, 35),
    _tablet("Samsung", "Galaxy Tab S9 Ultra", 12, 256, "Xám", 26_990_000, 8),
    _tablet("Samsung", "Galaxy Tab A9+", 4, 64, "Bạc", 4_990_000, 60),
    _tablet("Xiaomi", "Redmi Pad SE", 4, 128, "Xám", 3_990_000, 80),
    _tablet("Xiaomi", "Pad 6", 8, 256, "Xanh", 8_490_000, 30),
    _tablet("Apple", "iPad 9 WiFi", 3, 64, "Xám", 6_990_000, 20, "used"),
    _laptop("Apple", "MacBook Air M2 13 inch", 8, 256, "Xám", 22_990_000, 20),
    _laptop("Apple", "MacBook Air M3 15 inch", 16, 512, "Bạc", 33_990_000, 10),
    _laptop("Apple", "MacBook Pro M3 14 inch", 16, 512, "Đen", 42_990_000, 8),
    _laptop("Dell", "Inspiron 15 3520", 8, 256, "Bạc", 11_990_000, 30),
    _laptop("Dell", "XPS 13 9340", 16, 512, "Bạc", 36_990_000, 6),
    _laptop("HP", "Pavilion 15", 8, 512, "Bạc", 14_490_000, 25),
    _laptop("Lenovo", "IdeaPad Slim 3", 8, 512, "Xám", 12_490_000, 35),
    _laptop("Lenovo", "ThinkPad E14 Gen 5", 16, 512, "Đen", 19_990_000, 15),
    _laptop("ASUS", "Vivobook 15", 8, 512, "Bạc", 12_990_000, 28),
    _laptop("ASUS", "TUF Gaming F15", 16, 512, "Đen", 21_990_000, 14),
    _laptop("Acer", "Aspire 5", 8, 512, "Bạc", 13_490_000, 22),
    _laptop("Acer", "Nitro V 15", 16, 512, "Đen", 20_990_000, 12),
    _laptop("Dell", "Latitude 7420", 16, 256, "Xám", 10_990_000, 9, "used"),
]
