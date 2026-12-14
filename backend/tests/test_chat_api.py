"""POST /api/chat with a scripted stub in place of the Gemini client."""
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from google.genai import types

from app.db.session import get_conn
from app.main import app
from app.api.v1.chat import get_chat_client, rate_limiter
from tests.conftest import build_fixture_conn

SESSION = "session-test-1"


def text_reply(text: str):
    return SimpleNamespace(function_calls=None, text=text, candidates=[])


def tool_call(name: str, args: dict):
    content = types.Content(role="model", parts=[types.Part.from_function_call(name=name, args=args)])
    return SimpleNamespace(
        function_calls=[SimpleNamespace(name=name, args=args)],
        text=None,
        candidates=[SimpleNamespace(content=content)],
    )


def last_tool_response(stub, call_index: int = 1) -> dict:
    """The function_response payload sent back to the model in the given call."""
    return stub.calls[call_index]["contents"][-1].parts[0].function_response.response


def history_pairs(call: dict) -> list[tuple[str, str]]:
    return [(c.role, c.parts[0].text) for c in call["contents"]]


class StubClient:
    """Returns scripted responses in order and records every request."""

    def __init__(self, responses):
        self._responses = list(responses)
        self.calls: list[dict] = []
        self.models = SimpleNamespace(generate_content=self._generate)

    def _generate(self, **kwargs):
        self.calls.append({**kwargs, "contents": list(kwargs["contents"])})
        return self._responses.pop(0)


@pytest.fixture
def conn():
    connection = build_fixture_conn()
    yield connection
    connection.close()


@pytest.fixture
def make_client(conn):
    def build(stub):
        def override_conn():
            yield conn

        app.dependency_overrides[get_conn] = override_conn
        app.dependency_overrides[get_chat_client] = lambda: stub
        return TestClient(app)

    yield build
    app.dependency_overrides.clear()
    rate_limiter._hits.clear()


def post(client, message="xin chào", session_id=SESSION):
    return client.post("/api/chat", json={"message": message, "session_id": session_id})


def test_plain_reply(make_client):
    res = post(make_client(StubClient([text_reply("Chào bạn!")])))
    assert res.status_code == 200
    assert res.json() == {"reply": "Chào bạn!", "products": [], "sources": []}


def test_search_tool_result_returns_product_cards(make_client):
    stub = StubClient([
        tool_call("search_products", {"brand": "Samsung"}),
        text_reply("Có Galaxy S24 nhé."),
    ])
    body = post(make_client(stub), "có samsung không").json()

    assert body["reply"] == "Có Galaxy S24 nhé."
    assert [p["model"] for p in body["products"]] == ["Galaxy S24"]
    assert "Galaxy S24" in last_tool_response(stub)["result"]


def test_quote_price_tool_no_longer_exists(make_client):
    stub = StubClient([tool_call("quote_price", {"product_id": 1, "quantity": 20}), text_reply("ok")])
    post(make_client(stub), "lấy 20 iphone 15")
    declared = [d.name for d in stub.calls[0]["config"].tools[0].function_declarations]
    assert "quote_price" not in declared
    assert "error" in last_tool_response(stub)


def test_invalid_tool_input_is_reported_as_error_to_model(make_client):
    stub = StubClient([tool_call("get_product_detail", {"product_id": 0}), text_reply("xin lỗi")])
    assert post(make_client(stub)).status_code == 200
    assert "error" in last_tool_response(stub)


def test_tool_loop_is_capped_then_tools_forbidden(make_client):
    looping = [tool_call("search_products", {}) for _ in range(4)]
    stub = StubClient([*looping, text_reply("tổng kết")])
    assert post(make_client(stub)).json()["reply"] == "tổng kết"
    assert len(stub.calls) == 5
    assert stub.calls[-1]["config"].tool_config.function_calling_config.mode == types.FunctionCallingConfigMode.NONE


def test_history_is_persisted_and_sent_on_next_turn(make_client):
    stub = StubClient([text_reply("một"), text_reply("hai")])
    client = make_client(stub)
    post(client, "câu 1")
    post(client, "câu 2")
    assert history_pairs(stub.calls[1]) == [("user", "câu 1"), ("model", "một"), ("user", "câu 2")]


def test_message_over_500_chars_is_rejected(make_client):
    assert post(make_client(StubClient([])), "x" * 501).status_code == 422


def test_bad_session_id_is_rejected(make_client):
    assert post(make_client(StubClient([])), session_id="a b").status_code == 422


def test_rate_limit_returns_429(make_client):
    client = make_client(StubClient([text_reply("ok")] * 21))
    codes = [post(client).status_code for _ in range(21)]
    assert codes[:20] == [200] * 20 and codes[20] == 429


def test_missing_api_key_returns_503(conn, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    app.dependency_overrides[get_conn] = lambda: conn
    try:
        res = post(TestClient(app))
    finally:
        app.dependency_overrides.clear()
    assert res.status_code == 503


class TimingOutGemini:
    """google-genai lets httpx timeouts through unwrapped; the chat must still answer from the catalog."""

    def __init__(self):
        self.models = SimpleNamespace(generate_content=self._generate)

    def _generate(self, **kwargs):
        import httpx

        raise httpx.ReadTimeout("Gemini took too long")


def test_gemini_timeout_falls_back_to_catalog_instead_of_500(make_client):
    res = post(make_client(TimingOutGemini()), "iPhone 15 giá bao nhiêu")
    assert res.status_code == 200
    assert "iPhone 15" in res.json()["reply"]
