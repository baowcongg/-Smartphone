import logging
import sqlite3
from typing import Annotated, Any

import httpx
import openai
from fastapi import APIRouter, Depends, HTTPException, Request
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types

from app.core.config import gemini_api_key, vllm_api_key, vllm_base_url, vllm_model
from app.db.session import get_conn
from app.repositories.chat_repository import load_history, save_exchange
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_fallback_reply import fallback_reply
from app.services.chat_rate_limiter import RateLimiter
from app.services.chat_service import run_chat_turn
from app.services.chat_service_vllm import run_vllm_chat_turn
from app.services.chat_stock_context import find_stock, format_stock, quoted_products
from app.services.client_ip import client_ip
from app.services.rag_context import format_context, select_chunks, to_sources
from app.services.rag_retriever import Retriever, build_retriever

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")

rate_limiter = RateLimiter(max_requests=20, window_seconds=60)


def get_chat_client() -> Any:
    """FastAPI dependency (overridden in tests). The key stays server-side.
    VLLM_BASE_URL set -> OpenAI client pointed at the vLLM server; otherwise the Gemini client."""
    base_url = vllm_base_url()
    if base_url:
        if not vllm_model():
            raise HTTPException(503, "Chatbot chưa được cấu hình (thiếu VLLM_MODEL).")
        # vLLM ignores the key unless started with --api-key, but the SDK requires a non-empty value.
        return openai.OpenAI(base_url=base_url, api_key=vllm_api_key() or "EMPTY", timeout=60.0, max_retries=1)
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
    client: Annotated[Any, Depends(get_chat_client)],
    retriever: Annotated[Retriever | None, Depends(get_retriever)],
) -> ChatResponse:
    if not rate_limiter.allow(client_ip(request)):
        raise HTTPException(429, "Bạn gửi quá nhanh, vui lòng thử lại sau ít phút.")

    history = load_history(conn, body.session_id)
    # Question -> embedding -> retrieval -> (rerank) -> prompt context. A retrieval failure just means no documents.
    chunks = select_chunks(retriever, body.message)
    try:
        # Live prices first, then documents: the model must not depend on remembering to call the search tool.
        stock = find_stock(conn, body.message, history)
        context = "\n\n".join(filter(None, (format_stock(stock), format_context(chunks))))
        if vllm_base_url():
            reply, products = run_vllm_chat_turn(client, conn, vllm_model() or "", history, body.message, context)
        else:
            reply, products = run_chat_turn(client, conn, history, body.message, context)
        products = products or quoted_products(stock, reply)
    # google-genai re-raises httpx timeouts/connection errors as they are (not APIError); without httpx.TransportError a
    # slow Gemini answered the customer with a 500 instead of the catalog fallback. openai wraps its own.
    except (genai_errors.APIError, openai.APIError, httpx.TransportError):
        # The advisor is unreachable (quota, outage): answer from the catalog instead of failing the chat.
        # The turn is not saved, so the model never sees this canned answer as its own history later.
        logger.exception("Chat model call failed; answering from the catalog")
        reply, products = fallback_reply(conn, body.message)
        return ChatResponse(reply=reply, products=products, sources=to_sources(chunks))

    # Persist only after success so a failed turn does not leave an unanswered user message in history.
    save_exchange(conn, body.session_id, body.message, reply)
    return ChatResponse(reply=reply, products=products, sources=to_sources(chunks))
