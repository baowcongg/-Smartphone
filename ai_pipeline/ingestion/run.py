"""Standalone ingestion run: Documents -> Loader -> Clean -> Chunking -> Embedding -> pgvector.

    python -m ai_pipeline.ingestion.run [--documents-dir DIR] [--dry-run]

Unchanged documents (same content hash) are skipped, so re-running costs no embedding calls for them.
"""
import argparse
import logging
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from ai_pipeline import config
from ai_pipeline.embeddings.embedding_model import Embedder, OpenAIEmbedder
from ai_pipeline.ingestion.cleaner import clean_text
from ai_pipeline.ingestion.chunker import DEFAULT_MAX_CHARS, DEFAULT_OVERLAP_CHARS, chunk_text
from ai_pipeline.ingestion.indexer import ChunkIndex
from ai_pipeline.ingestion.loader import Document, load_documents

logger = logging.getLogger("ai_pipeline.ingestion")


@dataclass
class IngestStats:
    documents_seen: int = 0
    documents_skipped_unchanged: int = 0
    documents_indexed: int = 0
    chunks_written: int = 0


def ingest(
    documents: Iterable[Document],
    embedder: Embedder,
    index: ChunkIndex,
    max_chars: int = DEFAULT_MAX_CHARS,
    overlap: int = DEFAULT_OVERLAP_CHARS,
) -> IngestStats:
    stats = IngestStats()
    for doc in documents:
        stats.documents_seen += 1
        if index.stored_hash(doc.source) == doc.content_hash:
            stats.documents_skipped_unchanged += 1
            logger.info("unchanged, skipped: %s", doc.source)
            continue
        chunks = chunk_text(clean_text(doc.text), max_chars, overlap)
        vectors = embedder.embed(chunks)
        index.replace_document(doc.source, doc.content_hash, chunks, vectors)
        stats.documents_indexed += 1
        stats.chunks_written += len(chunks)
        logger.info("indexed %s (%d chunks)", doc.source, len(chunks))
    return stats


def _dry_run(documents: Iterable[Document], max_chars: int, overlap: int) -> int:
    total_docs = total_chunks = 0
    for doc in documents:
        count = len(chunk_text(clean_text(doc.text), max_chars, overlap))
        total_docs += 1
        total_chunks += count
        print(f"{doc.source}: {len(doc.text)} chars -> {count} chunks")
    print(f"dry run: {total_docs} documents, {total_chunks} chunks (nothing embedded or stored)")
    return 0


def _describe_database(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.hostname}:{parts.port}{parts.path}"  # never print credentials


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Load, chunk, embed and store documents in pgvector.")
    parser.add_argument("--documents-dir", type=Path, default=config.DEFAULT_DOCUMENTS_DIR)
    parser.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS)
    parser.add_argument("--overlap", type=int, default=DEFAULT_OVERLAP_CHARS)
    parser.add_argument("--dry-run", action="store_true", help="load and chunk only; no API calls, no database")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    try:
        if args.dry_run:
            return _dry_run(load_documents(args.documents_dir), args.max_chars, args.overlap)

        api_key, base_url = config.openai_api_key(), config.embedding_base_url()
        if not api_key and not base_url:
            print("Set OPENAI_API_KEY or EMBEDDING_BASE_URL (in ai_pipeline/.env).", file=sys.stderr)
            return 2
        import psycopg2

        embedder = OpenAIEmbedder(
            api_key, config.embedding_model(), config.embedding_dimensions(), base_url=base_url
        )
        try:
            conn = psycopg2.connect(config.database_url(), connect_timeout=10)
        except psycopg2.OperationalError as exc:
            print(f"Cannot connect to {_describe_database(config.database_url())}: {exc}", file=sys.stderr)
            return 3
        try:
            index = ChunkIndex(conn, embedder.dimensions)
            index.ensure_schema()
            stats = ingest(load_documents(args.documents_dir), embedder, index, args.max_chars, args.overlap)
        finally:
            conn.close()
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(
        f"done: {stats.documents_seen} documents seen, {stats.documents_indexed} indexed "
        f"({stats.chunks_written} chunks), {stats.documents_skipped_unchanged} unchanged"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
