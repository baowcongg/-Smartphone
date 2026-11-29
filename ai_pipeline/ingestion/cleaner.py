"""Step 1b - Clean: normalise a loaded document's text before chunking (Docs -> Clean -> Chunk in the pipeline)."""
import re
import unicodedata

# Zero-width and byte-order characters plus C0/C1 controls other than tab and newline (PDF extraction leaves these).
_INVISIBLE = re.compile("[​‌‍⁠﻿\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")
_NO_BREAK_SPACE = " "
_INLINE_SPACE_RUN = re.compile(r"[ \t]+")
_BLANK_LINE_RUN = re.compile(r"\n{3,}")


def clean_text(text: str) -> str:
    """Unicode NFC (so "ế" typed as e+marks equals the single character), no invisible characters, single spaces
    inside lines, no trailing spaces, and at most one blank line between paragraphs."""
    text = unicodedata.normalize("NFC", text).replace(_NO_BREAK_SPACE, " ")
    text = _INVISIBLE.sub("", text)
    lines = (_INLINE_SPACE_RUN.sub(" ", line).strip() for line in text.split("\n"))
    return _BLANK_LINE_RUN.sub("\n\n", "\n".join(lines)).strip()
