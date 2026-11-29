"""One chat turn: Gemini <-> tools loop. The genai client is injected so tests can stub it."""
import sqlite3
from typing import Any

from google.genai import types

from app.core.config import chat_model
from app.services.chat_system_prompt import SYSTEM_PROMPT
from app.services.chat_tool_definitions import GEMINI_TOOL
from app.services.chat_tool_executor import ToolError, execute_tool
from app.schemas.product import Product

MAX_TOOL_ROUNDS = 4
# Gemini 2.5+ counts thinking tokens against this cap, so keep headroom above the visible answer length.
MAX_OUTPUT_TOKENS = 4096


def _text_content(role: str, text: str) -> types.Content:
    return types.Content(role=role, parts=[types.Part(text=text)])


def run_chat_turn(
    client: Any,
    conn: sqlite3.Connection,
    history: list[dict[str, str]],
    user_message: str,
    context: str = "",
) -> tuple[str, list[Product]]:
    """history = prior plain-text turns [{role, content}]. Returns (reply text, products found by tools).

    context = retrieved document excerpts (RAG), appended to the system prompt; empty when nothing was retrieved.
    """
    contents: list[types.Content] = [
        _text_content("model" if turn["role"] == "assistant" else "user", turn["content"]) for turn in history
    ]
    contents.append(_text_content("user", user_message))
    shown: dict[int, Product] = {}
    model = chat_model()
    system = f"{SYSTEM_PROMPT}\n\n{context}" if context else SYSTEM_PROMPT

    for round_no in range(MAX_TOOL_ROUNDS + 1):
        # On the last round tools stay declared but are forbidden (mode NONE), forcing a text answer.
        config = types.GenerateContentConfig(
            system_instruction=system,
            tools=[GEMINI_TOOL],
            max_output_tokens=MAX_OUTPUT_TOKENS,
            # We run the tool loop ourselves so tool errors and shown products stay under our control.
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(
                    mode=types.FunctionCallingConfigMode.AUTO
                    if round_no < MAX_TOOL_ROUNDS
                    else types.FunctionCallingConfigMode.NONE
                )
            ),
        )
        response = client.models.generate_content(model=model, contents=contents, config=config)
        calls = response.function_calls or []
        if not calls:
            text = (response.text or "").strip()
            return text or "Xin lỗi, mình chưa trả lời được. Bạn nói rõ hơn giúp mình nhé.", list(shown.values())

        result_parts: list[types.Part] = []
        for call in calls:
            try:
                content, products = execute_tool(conn, call.name, dict(call.args or {}))
                for p in products:
                    shown[p.id] = p
                payload = {"result": content}
            except ToolError as exc:
                payload = {"error": str(exc)}
            result_parts.append(types.Part.from_function_response(name=call.name, response=payload))
        # Echo the model turn back verbatim (keeps thought signatures), then answer its calls.
        contents.append(response.candidates[0].content)
        contents.append(types.Content(role="user", parts=result_parts))

    raise RuntimeError("unreachable: last round forbids tools")
