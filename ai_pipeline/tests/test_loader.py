from pathlib import Path

import pytest

from ai_pipeline.ingestion.loader import load_documents


def minimal_pdf(text: str) -> bytes:
    """Smallest valid one-page PDF whose page text is `text` (ASCII only)."""
    content = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = b"%PDF-1.4\n"
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return out


def test_loads_md_txt_pdf_and_ignores_other_files(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("# Bảo hành\n\nĐổi trả trong 7 ngày.", encoding="utf-8")
    (tmp_path / "b.txt").write_text("giao hàng toàn quốc", encoding="utf-8")
    (tmp_path / "c.pdf").write_bytes(minimal_pdf("Hello wholesale"))
    (tmp_path / "ignored.png").write_bytes(b"\x89PNG")
    (tmp_path / "notes.docx").write_bytes(b"PK")

    docs = {d.source: d.text for d in load_documents(tmp_path)}

    assert set(docs) == {"a.md", "b.txt", "c.pdf"}
    assert docs["a.md"].startswith("# Bảo hành")
    assert docs["c.pdf"] == "Hello wholesale"


def test_walks_subdirectories_and_uses_relative_posix_source(tmp_path: Path) -> None:
    (tmp_path / "policies").mkdir()
    (tmp_path / "policies" / "return.md").write_text("trả hàng", encoding="utf-8")

    assert [d.source for d in load_documents(tmp_path)] == ["policies/return.md"]


def test_normalizes_newlines_and_strips_utf8_bom(tmp_path: Path) -> None:
    (tmp_path / "w.txt").write_bytes("﻿dòng 1\r\ndòng 2\r\n".encode("utf-8"))

    [doc] = load_documents(tmp_path)

    assert doc.text == "dòng 1\ndòng 2"


def test_skips_empty_and_unreadable_files_but_keeps_loading(tmp_path: Path) -> None:
    (tmp_path / "empty.md").write_text("   \n\n", encoding="utf-8")
    (tmp_path / "bad.txt").write_bytes(b"\xff\xfe\x00bad utf8 \xc3\x28")
    (tmp_path / "broken.pdf").write_bytes(b"not a pdf")
    (tmp_path / "good.md").write_text("ok", encoding="utf-8")

    assert [d.source for d in load_documents(tmp_path)] == ["good.md"]


def test_content_hash_changes_with_text(tmp_path: Path) -> None:
    path = tmp_path / "a.md"
    path.write_text("một", encoding="utf-8")
    [first] = load_documents(tmp_path)
    path.write_text("hai", encoding="utf-8")
    [second] = load_documents(tmp_path)

    assert first.content_hash != second.content_hash
    assert first.content_hash == first.content_hash


def test_missing_directory_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        list(load_documents(tmp_path / "nope"))
