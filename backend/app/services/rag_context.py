"""RAG steps 4-5: turn retrieved chunks into prompt context and into the source list returned to the UI."""
from app.core import config
from app.schemas.chat import Source
from app.services.rag_reranker import rerank
from app.services.rag_retriever import RetrievedChunk, Retriever, safe_retrieve

EXCERPT_CHARS = 200


def select_chunks(retriever: Retriever | None, question: str) -> list[RetrievedChunk]:
    """Retrieval + optional reranking: the chunks that go into the prompt, best first."""
    chunks = safe_retrieve(retriever, question)
    top_k = config.rag_top_k()
    return rerank(question, chunks, top_k) if config.rag_rerank_enabled() else chunks[:top_k]


def format_context(chunks: list[RetrievedChunk]) -> str:
    """Numbered excerpts appended to the system prompt; empty string when nothing relevant was found."""
    if not chunks:
        return ""
    blocks = [f"[{i}] (nguồn: {c.source})\n{c.content}" for i, c in enumerate(chunks, start=1)]
    return "TÀI LIỆU THAM KHẢO (đã truy xuất theo câu hỏi):\n\n" + "\n\n".join(blocks)


def to_sources(chunks: list[RetrievedChunk]) -> list[Source]:
    """One entry per document (its best chunk), for the "nguồn tham khảo" list under the answer."""
    seen: dict[str, Source] = {}
    for c in chunks:
        if c.source not in seen:
            excerpt = c.content.replace("\n", " ")
            seen[c.source] = Source(source=c.source, excerpt=excerpt[:EXCERPT_CHARS], score=round(c.score, 3))
    return list(seen.values())
