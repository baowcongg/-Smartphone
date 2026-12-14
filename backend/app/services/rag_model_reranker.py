"""RAG step 3 with a model: a cross-encoder (vLLM /rerank, e.g. Qwen/Qwen3-Reranker-0.6B) scores each chunk against
the question. Used instead of the keyword reranker when RERANK_BASE_URL and RERANK_MODEL are set.

Qwen3-Reranker is a yes/no judge trained on a fixed prompt. vLLM only applies that prompt when the server was started
with the matching --hf-overrides; without it raw text gets near-random scores. Wrapping query and documents here works
either way, so the template is always sent.
"""
import httpx

from app.core import config
from app.services.rag_retriever import RetrievedChunk

TIMEOUT_SECONDS = 10.0
# The reranker serves 2000-token inputs; one chunk is at most ~1000 characters, so this only guards odd documents.
MAX_DOCUMENT_CHARS = 3000
INSTRUCTION = "Given a customer question about phones and accessories, retrieve catalog passages that answer it"
_PREFIX = (
    "<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the Instruct "
    'provided. Note that the answer can only be "yes" or "no".<|im_end|>\n<|im_start|>user\n'
)
_SUFFIX = "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


def is_configured() -> bool:
    return bool(config.rerank_base_url() and config.rerank_model())


def _is_qwen3_reranker(model: str) -> bool:
    return "qwen3-reranker" in model.lower()


def model_rerank(question: str, chunks: list[RetrievedChunk], top_n: int) -> list[RetrievedChunk]:
    """Best `top_n` chunks by the reranker's relevance score (returned as the chunk score). Raises on any failure;
    the caller falls back to the keyword reranker."""
    if not chunks:
        return []
    model = config.rerank_model() or ""
    documents = [c.content[:MAX_DOCUMENT_CHARS] for c in chunks]
    query = question
    if _is_qwen3_reranker(model):
        query = f"{_PREFIX}<Instruct>: {INSTRUCTION}\n<Query>: {question}\n"
        documents = [f"<Document>: {d}{_SUFFIX}" for d in documents]
    headers = {"Authorization": f"Bearer {config.rerank_api_key()}"} if config.rerank_api_key() else {}
    response = httpx.post(
        f"{config.rerank_base_url()}/rerank",
        json={"model": model, "query": query, "documents": documents, "top_n": top_n},
        headers=headers,
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    results = sorted(response.json()["results"], key=lambda r: r["relevance_score"], reverse=True)[:top_n]
    return [
        RetrievedChunk(chunks[r["index"]].source, chunks[r["index"]].chunk_index, chunks[r["index"]].content,
                       float(r["relevance_score"]))
        for r in results
    ]
