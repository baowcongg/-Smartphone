"""Clean step and catalog export: no Postgres or API key needed."""
import sqlite3
import unicodedata

from ai_pipeline.ingestion.chunker import chunk_text
from ai_pipeline.ingestion.cleaner import clean_text
from ai_pipeline.ingestion.export_catalog_documents import export_catalog


def test_clean_collapses_whitespace_and_blank_lines():
    assert clean_text("a   b \t c  \n\n\n\n d e   \n") == "a b c\n\nd e"


def test_clean_removes_invisible_characters_but_keeps_tabs_as_space():
    assert clean_text("gi​á﻿\x00 trị\x07") == "giá trị"


def test_clean_composes_vietnamese_marks():
    decomposed = unicodedata.normalize("NFD", "Điện thoại Việt")
    assert decomposed != "Điện thoại Việt"
    assert clean_text(decomposed) == "Điện thoại Việt"


def test_clean_output_chunks_without_empty_pieces():
    assert all(chunk_text(clean_text("x\n\n\n\n\n\ny  \n\n  \n\nz")))


def catalog_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(
        """CREATE TABLE products (id INTEGER PRIMARY KEY, brand TEXT, model TEXT, ram_gb INT, rom_gb INT, color TEXT,
             condition TEXT, retail_price INT, stock INT, image_url TEXT, featured INT, category TEXT);
           INSERT INTO products VALUES (1,'Dell','XPS 13',16,512,'Bạc','new',39990000,6,'',0,'laptop');
           INSERT INTO products VALUES (2,'Sony','WH-1000XM5',0,0,'Đen','new',7490000,0,'',0,'audio');
           INSERT INTO products VALUES (3,'Apple','iPhone 15',6,128,'Xanh','new',21990000,5,'',1,'phone');"""
    )
    return conn


def test_export_writes_one_file_per_category_and_brand_and_skips_phones(tmp_path):
    written = export_catalog(catalog_conn(), tmp_path, ("tablet", "laptop", "audio", "accessory"))
    assert sorted(p.name for p in written) == ["catalog-audio-sony.md", "catalog-laptop-dell.md"]


def test_export_text_has_price_stock_and_no_wholesale_tiers_or_phantom_specs(tmp_path):
    export_catalog(catalog_conn(), tmp_path, ("laptop", "audio"))
    laptop = (tmp_path / "catalog-laptop-dell.md").read_text(encoding="utf-8")
    assert "## Dell XPS 13 16GB RAM 512GB - Bạc" in laptop
    assert "Giá bán 39.990.000 VND" in laptop
    assert "sỉ" not in laptop and "mua từ" not in laptop
    assert "tồn kho 6 máy" in laptop
    audio = (tmp_path / "catalog-audio-sony.md").read_text(encoding="utf-8")
    assert "GB" not in audio.split("## ", 1)[1] and "Hết hàng." in audio
