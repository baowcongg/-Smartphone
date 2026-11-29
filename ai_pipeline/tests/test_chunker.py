import pytest

from ai_pipeline.ingestion.chunker import chunk_text


def test_short_text_is_one_chunk() -> None:
    assert chunk_text("Xin chào quý khách.") == ["Xin chào quý khách."]


def test_blank_text_gives_no_chunks() -> None:
    assert chunk_text("") == []
    assert chunk_text("  \n\n \n ") == []


def test_small_paragraphs_are_packed_together_up_to_the_limit() -> None:
    text = "\n\n".join(["a" * 40] * 5)  # 5 paragraphs of 40 chars

    chunks = chunk_text(text, max_chars=100, overlap=10)

    assert chunks == ["\n\n".join(["a" * 40] * 2), "\n\n".join(["a" * 40] * 2), "a" * 40]
    assert all(len(c) <= 100 for c in chunks)


def test_paragraph_boundaries_are_kept_when_they_fit() -> None:
    chunks = chunk_text("đoạn một\n\nđoạn hai", max_chars=12, overlap=0)

    assert chunks == ["đoạn một", "đoạn hai"]


def test_long_paragraph_is_split_at_word_boundaries_within_limit() -> None:
    text = " ".join(f"từ{i:03d}" for i in range(200))  # one 1400+ char paragraph

    chunks = chunk_text(text, max_chars=200, overlap=30)

    assert len(chunks) > 1
    assert all(0 < len(c) <= 200 for c in chunks)
    assert all(not c.startswith(" ") and not c.endswith(" ") for c in chunks)
    joined = " ".join(chunks)
    assert all(f"từ{i:03d}" in joined for i in range(200)), "no word may be lost"


def test_long_paragraph_pieces_overlap() -> None:
    text = " ".join(f"w{i:03d}" for i in range(120))

    chunks = chunk_text(text, max_chars=100, overlap=30)

    shared = [set(a.split()) & set(b.split()) for a, b in zip(chunks, chunks[1:], strict=False)]
    assert all(shared), "each neighbouring pair must share some words"


def test_unbroken_token_longer_than_limit_is_hard_cut() -> None:
    chunks = chunk_text("x" * 250, max_chars=100, overlap=20)

    assert all(0 < len(c) <= 100 for c in chunks)
    assert sum(len(c) for c in chunks) >= 250


def test_tiny_limit_still_terminates() -> None:
    chunks = chunk_text("abcdefghij", max_chars=3, overlap=2)

    assert chunks and all(len(c) <= 3 for c in chunks)


@pytest.mark.parametrize(("max_chars", "overlap"), [(0, 0), (-5, 0), (10, 10), (10, -1), (10, 11)])
def test_invalid_limits_are_rejected(max_chars: int, overlap: int) -> None:
    with pytest.raises(ValueError):
        chunk_text("text", max_chars=max_chars, overlap=overlap)
