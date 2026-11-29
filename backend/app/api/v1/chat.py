import logging
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types

from app.core.config import gemini_api_key
from app.db.session import get_conn
from app.repositories.chat_repository import load_history, save_exchange
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_fallback_reply import fallback_reply
from app.services.chat_rate_limiter import RateLimiter
from app.services.chat_service import run_chat_turn
from app.services.rag_context import format_context, select_chunks, to_sources
from app.services.rag_retriever import Retriever, build_retriever

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")

rate_limiter = RateLimiter(max_requests=20, window_seconds=60)


def get_chat_client() -> genai.Client:
    """FastAPI dependency (overridden in tests). The key stays server-side."""
    api_key = gemini_api_key()
    if not api_key:
        raise HTTPException(503, "Chatbot chưa được cấu hình (thiếu GEMINI_API_KEY).")
    return genai.Client(api_key=api_key, http_options=genai_types.HttpOptions(timeout=30_000))  # timeout in ms


def get_retriever() -> Retriever | None:
    """FastAPI dependency (overridden in tests). None when RAG is not configured."""
    return build_retriever()


@router.post("/chat")
def chat(
    body: ChatRequest,
    request: Request,
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
    client: Annotated[genai.Client, Depends(get_chat_client)],
    retriever: Annotated[Retriever | None, Depends(get_retriever)],
) -> ChatResponse:
    ip = request.client.host if request.client else "unknown"
    if not rate_limiter.allow(ip):
        raise HTTPException(429, "Bạn gửi quá nhanh, vui lòng thử lại sau ít phút.")

    history = load_history(conn, body.session_id)
    # Question -> embedding -> retrieval -> (rerank) -> prompt context. A retrieval failure just means no documents.
    chunks = select_chunks(retriever, body.message)
    try:
        reply, products = run_chat_turn(client, conn, history, body.message, format_context(chunks))
    except genai_errors.APIError:
        # The advisor is unreachable (quota, outage): answer from the catalog instead of failing the chat.
        # The turn is not saved, so the model never sees this canned answer as its own history later.
        logger.exception("Gemini API call failed; answering from the catalog")
        reply, products = fallback_reply(conn, body.message)
        return ChatResponse(reply=reply, products=products, sources=to_sources(chunks))

    # Persist only after success so a failed turn does not leave an unanswered user message in history.
    save_exchange(conn, body.session_id, body.message, reply)
    return ChatResponse(reply=reply, products=products, sources=to_sources(chunks))
