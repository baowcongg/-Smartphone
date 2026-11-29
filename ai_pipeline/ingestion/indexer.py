"""Step 4 - Indexer: store chunk vectors in Postgres (pgvector). Re-running replaces a document's chunks."""
from psycopg2.extensions import connection
from psycopg2.extras import execute_values

TABLE = "document_chunks"
HNSW_MAX_DIMENSIONS = 2000  # pgvector cannot build an HNSW index on wider `vector` columns


def to_vector_literal(vector: list[float]) -> str:
    """pgvector text format, e.g. '[0.1,0.2]'; avoids needing a driver-side type adapter."""
    return "[" + ",".join(repr(float(x)) for x in vector) + "]"


class ChunkIndex:
    def __init__(self, conn: connection, dimensions: int) -> None:
        self._conn = conn
        self._dimensions = dimensions

    def ensure_schema(self) -> None:
        """Create extension, table and index if missing; refuse to run against a table of another vector width."""
        with self._conn, self._conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cur.execute(
                f"""CREATE TABLE IF NOT EXISTS {TABLE} (
                      id            BIGSERIAL PRIMARY KEY,
                      source        TEXT        NOT NULL,
                      chunk_index   INTEGER     NOT NULL,
                      content       TEXT        NOT NULL,
                      document_hash TEXT        NOT NULL,
                      embedding     vector({int(self._dimensions)}) NOT NULL,
                      created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
                      UNIQUE (source, chunk_index)
                    )"""
            )
            cur.execute(
                "SELECT atttypmod FROM pg_attribute WHERE attrelid = to_regclass(%s) AND attname = 'embedding'",
                (TABLE,),
            )
            existing = cur.fetchone()[0]
            if existing != self._dimensions:
                raise RuntimeError(
                    f"Table {TABLE} stores {existing}-dim vectors but the embedder produces {self._dimensions}. "
                    "Drop the table or use a matching EMBEDDING_DIMENSIONS."
                )
            if self._dimensions <= HNSW_MAX_DIMENSIONS:
                cur.execute(
                    f"CREATE INDEX IF NOT EXISTS {TABLE}_embedding_idx ON {TABLE} USING hnsw (embedding vector_cosine_ops)"
                )

    def stored_hash(self, source: str) -> str | None:
        with self._conn, self._conn.cursor() as cur:
            cur.execute(f"SELECT document_hash FROM {TABLE} WHERE source = %s LIMIT 1", (source,))
            row = cur.fetchone()
        return row[0] if row else None

    def replace_document(self, source: str, document_hash: str, chunks: list[str], vectors: list[list[float]]) -> None:
        """Atomically swap all chunks of `source`: readers never see a half-updated document."""
        if len(chunks) != len(vectors):
            raise ValueError("chunks and vectors must have the same length")
        for vector in vectors:
            if len(vector) != self._dimensions:
                raise ValueError(f"Expected {self._dimensions}-dim vector, got {len(vector)}")
        rows = [
            (source, i, chunk, document_hash, to_vector_literal(vector))
            for i, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True))
        ]
        with self._conn, self._conn.cursor() as cur:  # one transaction: commit on success, rollback on error
            cur.execute(f"DELETE FROM {TABLE} WHERE source = %s", (source,))
            execute_values(
                cur,
                f"INSERT INTO {TABLE} (source, chunk_index, content, document_hash, embedding) VALUES %s",
                rows,
                template="(%s, %s, %s, %s, %s::vector)",
            )
