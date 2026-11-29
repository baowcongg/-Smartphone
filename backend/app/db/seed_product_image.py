"""Image path of a non-phone product: a real photo in frontend/public/products/ if present, else the generated SVG card."""
import re
import unicodedata
from pathlib import Path

PRODUCT_IMAGE_DIR = Path(__file__).resolve().parents[3] / "frontend" / "public" / "products"
PHOTO_EXTENSIONS = ("jpg", "png", "webp")


def generated_image_url(brand: str, model: str) -> str:
    text = unicodedata.normalize("NFKD", f"{brand} {model}".replace("đ", "d").replace("Đ", "D").replace("+", " plus "))
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    slug = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    extension = next((e for e in PHOTO_EXTENSIONS if (PRODUCT_IMAGE_DIR / f"{slug}.{e}").is_file()), "svg")
    return f"/products/{slug}.{extension}"


PHONE_IMAGE_DIR = Path(__file__).resolve().parents[3] / "frontend" / "public" / "phones"


def phone_photo_url(brand: str, model: str) -> str:
    """URL of a phone photo (or, failing that, an illustrated card) in frontend/public/phones/ named after brand + model, or "" when there is none."""
    stem = Path(generated_image_url(brand, model)).stem
    extension = next((e for e in (*PHOTO_EXTENSIONS, "svg") if (PHONE_IMAGE_DIR / f"{stem}.{e}").is_file()), None)
    return f"/phones/{stem}.{extension}" if extension else ""
