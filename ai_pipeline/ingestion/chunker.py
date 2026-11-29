"""Step 2 - Chunking: split a document into paragraph-aligned chunks of at most `max_chars` characters."""
import re

DEFAULT_MAX_CHARS = 1000  # roughly 250-400 tokens, well under the embedding model's input limit
DEFAULT_OVERLAP_CHARS = 150

_PARAGRAPH_BREAK = re.compile(r"\n\s*\n")


def _split_long_paragraph(paragraph: str, max_chars: int, overlap: int) -> list[str]:
    """Hard-split a paragraph longer than max_chars at word boundaries; neighbouring pieces share `overlap` chars."""
    if len(paragraph) <= max_chars:
        return [paragraph]
    pieces: list[str] = []
    start = 0
    while start < len(paragraph):
        end = min(start + max_chars, len(paragraph))
        if end < len(paragraph):
            cut = paragraph.rfind(" ", start + max_chars // 2, end)  # prefer a word boundary in the second half
            end = cut if cut != -1 else end
        piece = paragraph[start:end].strip()
        if piece:
            pieces.append(piece)
        if end >= len(paragraph):
            break
        start = max(end - overlap, start + 1)  # always advance, even for tiny max_chars
    return pieces


def chunk_text(text: str, max_chars: int = DEFAULT_MAX_CHARS, overlap: int = DEFAULT_OVERLAP_CHARS) -> list[str]:
    """Pack whole paragraphs into chunks up to max_chars; oversized paragraphs are split with overlap.

    Returns no empty chunks, and every chunk is at most max_chars long.
    """
    if max_chars < 1:
        raise ValueError("max_chars must be positive")
    if not 0 <= overlap < max_chars:
        raise ValueError("overlap must be >= 0 and smaller than max_chars")

    chunks: list[str] = []
    current = ""
    for paragraph in (p.strip() for p in _PARAGRAPH_BREAK.split(text)):
        if not paragraph:
            continue
        for piece in _split_long_paragraph(paragraph, max_chars, overlap):
            if current and len(current) + 2 + len(piece) <= max_chars:
                current = f"{current}\n\n{piece}"
            else:
                if current:
                    chunks.append(current)
                current = piece
    if current:
        chunks.append(current)
    return chunks
