"""Data source -> documents: write the product catalog (SQLite, backend/data/phones.db) as markdown the pipeline ingests.

    python -m ai_pipeline.ingestion.export_catalog_documents [--database PATH] [--output-dir DIR]

One file per category and brand, e.g. catalog-laptop-dell.md. Phones already have hand-kept products-<brand>.md files,
so only the other categories are exported unless --categories says otherwise. Re-running overwrites the same files,
so prices and stock in the index follow the database after the next ingestion run.
"""
import argparse
import re
import sqlite3
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

from ai_pipeline import config

REPO_ROOT = config.PIPELINE_DIR.parent
DEFAULT_DATABASE = REPO_ROOT / "backend" / "data" / "phones.db"
NON_PHONE_CATEGORIES = ("tablet", "laptop", "audio", "accessory")
CATEGORY_TITLES = {
    "phone": "điện thoại", "tablet": "máy tính bảng", "laptop": "laptop", "audio": "âm thanh và mic thu âm", "accessory": "phụ kiện",
}
CATEGORY_UNITS = {"phone": "máy", "tablet": "máy", "laptop": "máy", "audio": "sản phẩm", "accessory": "sản phẩm"}


def _slug(text: str) -> str:
    """ASCII file-name slug: 'Cường lực' -> 'cuong-luc'."""
    ascii_text = unicodedata.normalize("NFD", text).replace("đ", "d").replace("Đ", "D").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")


def _vnd(amount: int) -> str:
    return f"{amount:,}".replace(",", ".") + " VND"


def _storage(gb: int) -> str:
    return f"{gb // 1024}TB" if gb >= 1024 and gb % 1024 == 0 else f"{gb}GB"


def _title(row: sqlite3.Row) -> str:
    spec = f" {row['ram_gb']}GB RAM {_storage(row['rom_gb'])}" if row["ram_gb"] else ""
    return f"{row['brand']} {row['model']}{spec} - {row['color']}"


def _section(row: sqlite3.Row) -> str:
    unit = CATEGORY_UNITS[row["category"]]
    condition = "mới 100%" if row["condition"] == "new" else "hàng 99% (đã qua sử dụng)"
    spec = f", {row['ram_gb']}GB RAM, {_storage(row['rom_gb'])} bộ nhớ trong" if row["ram_gb"] else ""
    stock = f"Còn hàng, tồn kho {row['stock']} {unit}." if row["stock"] > 0 else "Hết hàng."
    return (
        f"## {_title(row)}\n\n"
        f"{row['brand']} {row['model']} ({CATEGORY_TITLES[row['category']]}){spec}, màu {row['color']}, tình trạng {condition}. "
        f"Giá bán {_vnd(row['retail_price'])}. {stock}"
    )


def export_catalog(conn: sqlite3.Connection, output_dir: Path, categories: tuple[str, ...]) -> list[Path]:
    """Write catalog-<category>-<brand>.md for every category/brand present; returns the written paths."""
    conn.row_factory = sqlite3.Row
    placeholders = ",".join("?" * len(categories))
    rows = conn.execute(
        f"SELECT * FROM products WHERE category IN ({placeholders}) ORDER BY category, brand, model, id", categories
    ).fetchall()
    groups: dict[tuple[str, str], list[sqlite3.Row]] = defaultdict(list)
    for row in rows:
        groups[(row["category"], row["brand"])].append(row)

    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for (category, brand), items in groups.items():
        slug = _slug(brand)
        path = output_dir / f"catalog-{category}-{slug}.md"
        body = "\n\n".join(_section(r) for r in items)
        header = f"# Sản phẩm {CATEGORY_TITLES[category]} {brand}\n\nDanh mục {CATEGORY_TITLES[category]} {brand} đang bán tại cửa hàng.\n\n"
        path.write_text(header + body + "\n", encoding="utf-8")
        written.append(path)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export the product catalog as markdown documents for ingestion.")
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE)
    parser.add_argument("--output-dir", type=Path, default=config.DEFAULT_DOCUMENTS_DIR)
    parser.add_argument("--categories", nargs="+", default=list(NON_PHONE_CATEGORIES), choices=list(CATEGORY_TITLES))
    args = parser.parse_args(argv)
    if not args.database.is_file():
        print(f"error: database not found: {args.database}", file=sys.stderr)
        return 1
    conn = sqlite3.connect(args.database)
    try:
        written = export_catalog(conn, args.output_dir, tuple(args.categories))
    finally:
        conn.close()
    print(f"exported {len(written)} documents to {args.output_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
