"""One chat turn against a vLLM server (OpenAI-compatible API): model <-> tools loop.
Mirrors chat_service.run_chat_turn; the OpenAI client is injected so tests can stub it."""
import json
import re
import sqlite3
from typing import Any

from app.core.config import vllm_enable_thinking
from app.schemas.product import Product
from app.services.chat_service import MAX_OUTPUT_TOKENS, MAX_TOOL_ROUNDS
from app.services.chat_system_prompt import SYSTEM_PROMPT
from app.services.chat_tool_definitions import OPENAI_TOOLS
from app.services.chat_tool_executor import ToolError, execute_tool

EMPTY_REPLY = "Xin lỗi, mình chưa trả lời được. Bạn nói rõ hơn giúp mình nhé."
THINK_END = "</think>"


# Qwen sometimes slips Chinese words into Vietnamese answers ("-性价比较高的 RAM cao"). Vietnamese never uses Han
# characters or CJK punctuation, so they are removed from the reply shown to the customer.
_CJK = re.compile(r"[　-〿㐀-䶿一-鿿＀-｠]+")


_CJK_PUNCTUATION = str.maketrans({"。": ".", "，": ",", "：": ":", "！": "!", "？": "?", "（": "(", "）": ")", "；": ";"})


def remove_cjk(text: str) -> str:
    return re.sub(r"[ \t]{2,}", " ", _CJK.sub("", text.translate(_CJK_PUNCTUATION))).strip()


def strip_reasoning(text: str | None) -> str:
    """Qwen3-style models think before answering. A vLLM started without --reasoning-parser returns that thinking
    inside `content` ("...</think>\\n\\nanswer", the opening tag sits in the prompt), so keep only what follows."""
    text = text or ""
    if THINK_END in text:
        text = text.rsplit(THINK_END, 1)[1]
    return text.strip()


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
        if not vllm_enable_thinking():
            # Qwen3 chat template switch (VLLM_ENABLE_THINKING=0): faster, but the model then rarely calls tools.
            kwargs["extra_body"] = {"chat_template_kwargs": {"enable_thinking": False}}
        # The last round declares no tools at all, forcing a text answer (tool_choice "none" is not on every vLLM build).
        if round_no < MAX_TOOL_ROUNDS:
            kwargs["tools"] = OPENAI_TOOLS
        message = client.chat.completions.create(**kwargs).choices[0].message
        calls = getattr(message, "tool_calls", None) or []
        # On the last round tools are not declared, so any tool call a model still emits is ignored.
        if not calls or round_no == MAX_TOOL_ROUNDS:
            return remove_cjk(strip_reasoning(message.content)) or EMPTY_REPLY, list(shown.values())

        messages.append({
            "role": "assistant",
            "content": strip_reasoning(message.content) or None,
            "tool_calls": [
                {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in calls
            ],
        })
        for call in calls:
            payload = _run_tool_call(conn, call, shown)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(payload, ensure_ascii=False)})

    raise RuntimeError("unreachable: the last round always returns")
