"""RAG step 3 (optional): reorder candidates by blending vector similarity with exact keyword overlap.

Pure vector search can rank a chunk about a different model first ("iPhone 15 Pro" for "iPhone 15"); counting the
question's literal words in the chunk corrects that without another model call. Disable with RAG_RERANK=0.
"""
import re

from app.repositories.product_repository import normalize_text
from app.services.rag_retriever import RetrievedChunk

VECTOR_WEIGHT = 0.7
KEYWORD_WEIGHT = 0.3
_WORD = re.compile(r"[a-z0-9+]+")


def _words(text: str) -> set[str]:
    return set(_WORD.findall(normalize_text(text)))


def rerank(question: str, chunks: list[RetrievedChunk], top_n: int) -> list[RetrievedChunk]:
    """Best `top_n` chunks by blended score; the returned score is the blended one."""
    wanted = _words(question)
    if not wanted:
        return chunks[:top_n]
    scored = []
    for chunk in chunks:
        overlap = len(wanted & _words(chunk.content)) / len(wanted)
        blended = VECTOR_WEIGHT * chunk.score + KEYWORD_WEIGHT * overlap
        scored.append(RetrievedChunk(chunk.source, chunk.chunk_index, chunk.content, blended))
    return sorted(scored, key=lambda c: c.score, reverse=True)[:top_n]
