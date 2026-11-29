"""Step 1 - Loader: read .md / .txt / .pdf files under a directory into plain-text Documents."""
import hashlib
import logging
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

SUPPORTED_SUFFIXES = {".md", ".txt", ".pdf"}


@dataclass(frozen=True)
class Document:
    source: str  # path relative to the documents directory, '/'-separated; stable identity of the document
    text: str

    @property
    def content_hash(self) -> str:
        """Changes whenever the text changes; lets the indexer skip unchanged documents."""
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


def _read_pdf(path: Path) -> str:
    from pypdf import PdfReader  # imported lazily: only PDF users need it

    return "\n\n".join(page.extract_text() or "" for page in PdfReader(path).pages)


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def load_documents(root: Path) -> Iterator[Document]:
    """Yield one Document per readable, non-empty supported file (sorted by path).

    A file that cannot be read (bad encoding, encrypted/corrupt PDF) is logged and skipped so one
    bad file does not stop the whole run.
    """
    if not root.is_dir():
        raise FileNotFoundError(f"Documents directory not found: {root}")
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        source = path.relative_to(root).as_posix()
        try:
            raw = _read_pdf(path) if path.suffix.lower() == ".pdf" else _read_text(path)
        except Exception:  # noqa: BLE001 - any parser failure means "skip this file"
            logger.exception("Skipping unreadable file: %s", source)
            continue
        text = raw.replace("\r\n", "\n").replace("\r", "\n").strip()
        if not text:
            logger.warning("Skipping empty file: %s", source)
            continue
        yield Document(source=source, text=text)
