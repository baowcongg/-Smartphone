import hashlib
import uuid
from collections.abc import Iterator

import psycopg2
import pytest

from ai_pipeline import config

TEST_DIMENSIONS = 8


class FakeEmbedder:
    """Deterministic stand-in for the OpenAI client: same text -> same vector. Counts calls for skip tests."""

    def __init__(self, dimensions: int = TEST_DIMENSIONS) -> None:
        self.dimensions = dimensions
        self.calls: list[list[str]] = []

    def embed(self, texts: list[str]) -> list[list[float]]:
        self.calls.append(list(texts))
        return [
            [b / 255 for b in hashlib.sha256(t.encode("utf-8")).digest()[: self.dimensions]]
            for t in texts
        ]


@pytest.fixture
def embedder() -> FakeEmbedder:
    return FakeEmbedder()


@pytest.fixture
def pg_conn() -> Iterator[psycopg2.extensions.connection]:
    """Connection whose search_path points at a throwaway schema, so tests never touch real data."""
    url = config.database_url()
    schema = f"ingest_test_{uuid.uuid4().hex[:10]}"
    try:
        admin = psycopg2.connect(url, connect_timeout=3)
    except psycopg2.OperationalError as exc:
        pytest.skip(f"Postgres not reachable (start it with `docker compose up -d`): {exc}")
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector")  # in public, so the test schema never owns it
        cur.execute(f"CREATE SCHEMA {schema}")
    conn = psycopg2.connect(url, options=f"-c search_path={schema},public")
    try:
        yield conn
    finally:
        conn.close()
        with admin.cursor() as cur:
            cur.execute(f"DROP SCHEMA {schema} CASCADE")
        admin.close()
