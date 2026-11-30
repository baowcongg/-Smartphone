"""One chat turn against a vLLM server (OpenAI-compatible API): model <-> tools loop.
Mirrors chat_service.run_chat_turn; the OpenAI client is injected so tests can stub it."""
import json
import sqlite3
from typing import Any

from app.schemas.product import Product
from app.services.chat_service import MAX_OUTPUT_TOKENS, MAX_TOOL_ROUNDS
from app.services.chat_system_prompt import SYSTEM_PROMPT
from app.services.chat_tool_definitions import OPENAI_TOOLS
from app.services.chat_tool_executor import ToolError, execute_tool

EMPTY_REPLY = "Xin lỗi, mình chưa trả lời được. Bạn nói rõ hơn giúp mình nhé."


def _run_tool_call(conn: sqlite3.Connection, call: Any, shown: dict[int, Product]) -> dict:
    """Executes one model tool call and returns the payload to send back. Bad JSON / input is reported, not raised."""
    try:
        args = json.loads(call.function.arguments or "{}")
    except json.JSONDecodeError:
        return {"error": "Tham số không phải JSON hợp lệ"}
    try:
        content, products = execute_tool(conn, call.function.name, args)
    except ToolError as exc:
        return {"error": str(exc)}
    for p in products:
        shown[p.id] = p
    return {"result": content}


def run_vllm_chat_turn(
    client: Any,
    conn: sqlite3.Connection,
    model: str,
    history: list[dict[str, str]],
    user_message: str,
    context: str = "",
) -> tuple[str, list[Product]]:
    """history = prior plain-text turns [{role, content}]. Returns (reply text, products found by tools)."""
    system = f"{SYSTEM_PROMPT}\n\n{context}" if context else SYSTEM_PROMPT
    messages: list[dict[str, Any]] = [{"role": "system", "content": system}]
    messages += [{"role": t["role"], "content": t["content"]} for t in history]
    messages.append({"role": "user", "content": user_message})
    shown: dict[int, Product] = {}

    for round_no in range(MAX_TOOL_ROUNDS + 1):
        kwargs: dict[str, Any] = {"model": model, "messages": messages, "max_tokens": MAX_OUTPUT_TOKENS}
        # The last round declares no tools at all, forcing a text answer (tool_choice "none" is not on every vLLM build).
        if round_no < MAX_TOOL_ROUNDS:
            kwargs["tools"] = OPENAI_TOOLS
        message = client.chat.completions.create(**kwargs).choices[0].message
        calls = getattr(message, "tool_calls", None) or []
        # On the last round tools are not declared, so any tool call a model still emits is ignored.
        if not calls or round_no == MAX_TOOL_ROUNDS:
            return (message.content or "").strip() or EMPTY_REPLY, list(shown.values())

        messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in calls
            ],
        })
        for call in calls:
            payload = _run_tool_call(conn, call, shown)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(payload, ensure_ascii=False)})

    raise RuntimeError("unreachable: the last round always returns")
