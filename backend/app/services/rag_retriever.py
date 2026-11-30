"""RAG steps 1-2: embed the question, then fetch the nearest chunks from pgvector (document_chunks)."""
import logging
from collections.abc import Callable
from dataclasses import dataclass

from app.core import config

logger = logging.getLogger(__name__)

# Fetch more candidates than we keep so the optional reranker has something to reorder.
CANDIDATE_MULTIPLIER = 3


@dataclass(frozen=True)
class RetrievedChunk:
    source: str  # document path relative to ai_pipeline/data/documents
    chunk_index: int
    content: str
    score: float  # cosine similarity, 0..1 (higher = closer)


# A retriever maps a question to candidate chunks, best first. Injected into the chat endpoint so tests can fake it.
Retriever = Callable[[str], list[RetrievedChunk]]


def _vector_literal(vector: list[float]) -> str:
    return "[" + ",".join(repr(float(x)) for x in vector) + "]"


def _embed_query(text: str) -> list[float]:
    from openai import OpenAI  # lazy: the package is only needed when RAG is configured

    base_url = config.embedding_base_url()
    # A custom endpoint (vLLM) rejects `dimensions` for models without matryoshka support; OpenAI needs it.
    extra = {} if base_url else {"dimensions": config.embedding_dimensions()}
    client = OpenAI(
        api_key=config.openai_api_key() or "EMPTY", base_url=base_url, timeout=15.0, max_retries=1
    )
    response = client.embeddings.create(model=config.embedding_model(), input=[text], **extra)
    return response.data[0].embedding


def _search_chunks(vector: list[float], limit: int) -> list[RetrievedChunk]:
    import psycopg2

    literal = _vector_literal(vector)
    conn = psycopg2.connect(config.rag_database_url(), connect_timeout=3)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT source, chunk_index, content, 1 - (embedding <=> %s::vector) AS score
                   FROM document_chunks ORDER BY embedding <=> %s::vector LIMIT %s""",
                (literal, literal, limit),
            )
            return [RetrievedChunk(s, i, c, float(score)) for s, i, c, score in cur.fetchall()]
    finally:
        conn.close()


def retrieve(question: str) -> list[RetrievedChunk]:
    """Query embedding -> vector search. Raises on missing config or an unreachable index; the caller degrades."""
    candidates = _search_chunks(_embed_query(question), config.rag_top_k() * CANDIDATE_MULTIPLIER)
    return [c for c in candidates if c.score >= config.rag_min_score()]


def build_retriever() -> Retriever | None:
    """The real retriever, or None when RAG is not configured (neither OPENAI_API_KEY nor EMBEDDING_BASE_URL): chat then works without it."""
    return retrieve if config.openai_api_key() or config.embedding_base_url() else None


def safe_retrieve(retriever: Retriever | None, question: str) -> list[RetrievedChunk]:
    """Never let a broken index or embedding call fail the chat turn; log and answer without documents."""
    if retriever is None:
        return []
    try:
        return retriever(question)
    except Exception:  # noqa: BLE001 - any retrieval failure (network, DB down, missing package) must degrade
        logger.exception("RAG retrieval failed; answering without documents")
        return []
