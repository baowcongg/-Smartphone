"""Settings for the ingestion pipeline, read from ai_pipeline/.env or the process environment."""
import os
from pathlib import Path

from dotenv import load_dotenv

PIPELINE_DIR = Path(__file__).resolve().parent
load_dotenv(PIPELINE_DIR / ".env")

DEFAULT_DOCUMENTS_DIR = PIPELINE_DIR / "data" / "documents"
# Local development database from docker-compose.yml; override DATABASE_URL anywhere else.
DEFAULT_DATABASE_URL = "postgresql://chatbot:chatbot_dev@127.0.0.1:5433/chatbot"
DEFAULT_EMBEDDING_MODEL = "text-embedding-3-small"
DEFAULT_EMBEDDING_DIMENSIONS = 1536


def database_url() -> str:
    return os.environ.get("DATABASE_URL") or DEFAULT_DATABASE_URL


def openai_api_key() -> str | None:
    return os.environ.get("OPENAI_API_KEY") or None


def embedding_model() -> str:
    return os.environ.get("EMBEDDING_MODEL") or DEFAULT_EMBEDDING_MODEL


def embedding_dimensions() -> int:
    return int(os.environ.get("EMBEDDING_DIMENSIONS") or DEFAULT_EMBEDDING_DIMENSIONS)
