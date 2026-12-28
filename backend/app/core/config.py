"""Environment-driven settings. Importing this module loads backend/.env once."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # backend/.env (GEMINI_API_KEY, CHAT_MODEL, DATABASE_PATH)

DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "phones.db"
DEFAULT_CHAT_MODEL = "gemini-3.8-flash"


def database_path() -> str:
    return os.environ.get("DATABASE_PATH") or str(DEFAULT_DB_PATH)


def chat_model() -> str:
    return os.environ.get("CHAT_MODEL") or DEFAULT_CHAT_MODEL


def vllm_base_url() -> str | None:
    """OpenAI-compatible endpoint of a self-hosted vLLM server (e.g. https://host/v1). When set, the chat
    uses vLLM instead of Gemini; unset keeps Gemini."""
    return (os.environ.get("VLLM_BASE_URL") or "").strip().rstrip("/") or None


def vllm_api_key() -> str | None:
    return os.environ.get("VLLM_API_KEY") or None


def vllm_model() -> str | None:
    """Must equal the `id` returned by GET {VLLM_BASE_URL}/models (vLLM --served-model-name)."""
    return os.environ.get("VLLM_MODEL") or None


def vllm_enable_thinking() -> bool:
    """Qwen3-family models "think" before answering. On by default: with thinking off, Qwen answered from memory and
    skipped the search_products tool in most turns (measured 1/3 vs 3/3). The thinking text is stripped from replies."""
    return os.environ.get("VLLM_ENABLE_THINKING", "1") != "0"


def cookie_secure() -> bool:
    """Set COOKIE_SECURE=1 when served over HTTPS so the session cookie never travels over plain HTTP."""
    return os.environ.get("COOKIE_SECURE") == "1"


def origin_secret() -> str | None:
    """Shared with the Vercel project (same variable name there), whose proxy sends it with every /api request.
    Unset means forwarded visitor IPs are never trusted."""
    return (os.environ.get("ORIGIN_SECRET") or "").strip() or None


def login_csv_path() -> Path | None:
    """Excel-readable log of sign-ups and logins. Defaults to next to the database (so it lands on the
    persistent disk when deployed); LOGIN_LOG_CSV=off disables it."""
    configured = os.environ.get("LOGIN_LOG_CSV")
    if configured and configured.lower() in ("off", "0", "false"):
        return None
    return Path(configured) if configured else Path(database_path()).parent / "login-history.csv"


def admin_password() -> str | None:
    """Password of the /api/admin endpoints (HTTP Basic, any username). Unset means the admin area is switched off."""
    return os.environ.get("LEADS_ADMIN_PASSWORD") or None


def gemini_api_key() -> str | None:
    return os.environ.get("GEMINI_API_KEY") or None


# --- RAG (retrieval over the pgvector index written by ai_pipeline/) ---
DEFAULT_RAG_DATABASE_URL = "postgresql://chatbot:chatbot_dev@127.0.0.1:5433/chatbot"


def openai_api_key() -> str | None:
    return os.environ.get("OPENAI_API_KEY") or None


def embedding_base_url() -> str | None:
    """OpenAI-compatible embeddings endpoint (e.g. a vLLM server, https://host/embed/v1). When set it replaces
    api.openai.com: no key is required and `dimensions` is not sent (the model's native size is used)."""
    return (os.environ.get("EMBEDDING_BASE_URL") or "").strip().rstrip("/") or None


def rag_database_url() -> str:
    return os.environ.get("RAG_DATABASE_URL") or DEFAULT_RAG_DATABASE_URL


def embedding_model() -> str:
    """Must be the model the ai_pipeline used to index, or query and chunk vectors are not comparable."""
    return os.environ.get("EMBEDDING_MODEL") or "text-embedding-3-small"


def embedding_dimensions() -> int:
    return int(os.environ.get("EMBEDDING_DIMENSIONS") or 1536)


def rag_top_k() -> int:
    return int(os.environ.get("RAG_TOP_K") or 4)


def rag_min_score() -> float:
    """Cosine similarity below this is treated as unrelated and dropped."""
    return float(os.environ.get("RAG_MIN_SCORE") or 0.25)


def rag_rerank_enabled() -> bool:
    return os.environ.get("RAG_RERANK", "1") != "0"


def rerank_base_url() -> str | None:
    """vLLM reranker endpoint (e.g. https://host/rerank/v1). When set with RERANK_MODEL, a cross-encoder reorders the
    retrieved chunks; otherwise (or if the call fails) the keyword reranker is used."""
    return (os.environ.get("RERANK_BASE_URL") or "").strip().rstrip("/") or None


def rerank_model() -> str | None:
    return os.environ.get("RERANK_MODEL") or None


def rerank_api_key() -> str | None:
    return os.environ.get("RERANK_API_KEY") or None
