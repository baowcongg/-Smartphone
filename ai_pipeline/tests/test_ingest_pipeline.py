"""Chunk -> embed -> pgvector flow. Needs a reachable Postgres with pgvector (see conftest.pg_conn)."""
import pytest

from ai_pipeline.ingestion.indexer import ChunkIndex, to_vector_literal
from ai_pipeline.ingestion.loader import Document
from ai_pipeline.ingestion.run import ingest

TEST_DIMENSIONS = 8  # matches the FakeEmbedder fixture in conftest.py


@pytest.fixture
def index(pg_conn) -> ChunkIndex:
    idx = ChunkIndex(pg_conn, TEST_DIMENSIONS)
    idx.ensure_schema()
    return idx


def rows(conn, source: str) -> list[tuple]:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT chunk_index, content, document_hash, embedding::text FROM document_chunks "
            "WHERE source = %s ORDER BY chunk_index",
            (source,),
        )
        return cur.fetchall()


def test_ingest_stores_every_chunk_with_its_vector(pg_conn, index, embedder) -> None:
    doc = Document("policy.md", "đoạn một\n\nđoạn hai\n\nđoạn ba")

    stats = ingest([doc], embedder, index, max_chars=12, overlap=0)

    stored = rows(pg_conn, "policy.md")
    assert [r[1] for r in stored] == ["đoạn một", "đoạn hai", "đoạn ba"]
    assert {r[2] for r in stored} == {doc.content_hash}
    stored_vector = [float(x) for x in stored[0][3].strip("[]").split(",")]
    expected_vector = embedder.embed(["đoạn một"])[0]
    assert stored_vector == pytest.approx(expected_vector, abs=1e-6)  # pgvector keeps float32
    assert (stats.documents_indexed, stats.chunks_written, stats.documents_skipped_unchanged) == (1, 3, 0)


def test_rerun_with_unchanged_document_makes_no_embedding_calls(index, embedder) -> None:
    doc = Document("a.md", "nội dung")
    ingest([doc], embedder, index)
    embedder.calls.clear()

    stats = ingest([doc], embedder, index)

    assert embedder.calls == []
    assert (stats.documents_skipped_unchanged, stats.documents_indexed) == (1, 0)


def test_changed_document_replaces_old_chunks_without_leftovers(pg_conn, index, embedder) -> None:
    ingest([Document("a.md", "một\n\nhai\n\nba")], embedder, index, max_chars=5, overlap=0)
    assert len(rows(pg_conn, "a.md")) == 3

    ingest([Document("a.md", "chỉ còn một đoạn")], embedder, index, max_chars=50, overlap=0)

    stored = rows(pg_conn, "a.md")
    assert [r[1] for r in stored] == ["chỉ còn một đoạn"]


def test_documents_do_not_overwrite_each_other(pg_conn, index, embedder) -> None:
    ingest([Document("a.md", "alpha"), Document("b.md", "beta")], embedder, index)

    assert [r[1] for r in rows(pg_conn, "a.md")] == ["alpha"]
    assert [r[1] for r in rows(pg_conn, "b.md")] == ["beta"]


def test_failed_embedding_leaves_previous_version_intact(pg_conn, index, embedder) -> None:
    ingest([Document("a.md", "bản cũ")], embedder, index)

    class Broken:
        dimensions = TEST_DIMENSIONS

        def embed(self, texts):
            raise RuntimeError("API down")

    with pytest.raises(RuntimeError):
        ingest([Document("a.md", "bản mới")], Broken(), index)

    assert [r[1] for r in rows(pg_conn, "a.md")] == ["bản cũ"]


def test_wrong_vector_width_is_rejected_before_writing(pg_conn, index) -> None:
    with pytest.raises(ValueError):
        index.replace_document("a.md", "h", ["x"], [[0.1, 0.2]])

    assert rows(pg_conn, "a.md") == []


def test_existing_table_with_different_dimensions_is_refused(pg_conn, index) -> None:
    with pytest.raises(RuntimeError, match="stores 8-dim"):
        ChunkIndex(pg_conn, TEST_DIMENSIONS + 1).ensure_schema()


def test_similarity_query_returns_the_closest_chunk(pg_conn, index, embedder) -> None:
    ingest([Document("a.md", "bảo hành 12 tháng\n\ngiao hàng nhanh")], embedder, index, max_chars=25, overlap=0)
    query = to_vector_literal(embedder.embed(["giao hàng nhanh"])[0])

    with pg_conn.cursor() as cur:
        cur.execute("SELECT content FROM document_chunks ORDER BY embedding <=> %s::vector LIMIT 1", (query,))
        assert cur.fetchone()[0] == "giao hàng nhanh"


def test_schema_setup_is_idempotent(index) -> None:
    index.ensure_schema()
    index.ensure_schema()

